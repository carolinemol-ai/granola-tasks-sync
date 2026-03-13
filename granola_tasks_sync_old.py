#!/usr/bin/env python3
"""
Granola to Google Tasks Sync
Automatically syncs action items from Granola meeting notes to Google Tasks.
"""

import json
import os
import re
import pickle
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Google Tasks API scopes
SCOPES = ['https://www.googleapis.com/auth/tasks']

# Paths
HOME = Path.home()
GRANOLA_CACHE = HOME / "Library/Application Support/Granola/cache-v3.json"
TOKEN_FILE = Path(__file__).parent / "token.pickle"
CREDENTIALS_FILE = Path(__file__).parent / "credentials.json"
SYNCED_ITEMS_FILE = Path(__file__).parent / "synced_items.json"
CONFIG_FILE = Path(__file__).parent / "config.json"


class GranolaCacheHandler(FileSystemEventHandler):
    """Watches Granola cache file for changes."""

    def __init__(self, sync_callback):
        self.sync_callback = sync_callback
        self.last_sync = 0

    def on_modified(self, event):
        if event.src_path == str(GRANOLA_CACHE):
            # Debounce: only sync if more than 5 seconds since last sync
            if time.time() - self.last_sync > 5:
                print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Granola cache updated, syncing...")
                self.sync_callback()
                self.last_sync = time.time()


class GranolaTasksSync:
    """Main sync class for Granola to Google Tasks."""

    def __init__(self):
        self.service = None
        self.synced_items: Set[str] = self.load_synced_items()
        self.config = self.load_config()
        self.task_list_ids = {}  # Maps list name to list ID

    def load_config(self) -> Dict:
        """Load configuration."""
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)

        # Default configuration
        return {
            "task_list_name": "Granola Action Items",
            "keywords": ["Next Steps", "Action Items", "To Do", "TODO", "Follow up"],
            "assignee_keywords": ["Caroline", "I will", "I'll", "my action"]
        }

    def save_config(self):
        """Save configuration."""
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.config, f, indent=2)

    def load_synced_items(self) -> Set[str]:
        """Load set of already synced item IDs."""
        if SYNCED_ITEMS_FILE.exists():
            with open(SYNCED_ITEMS_FILE, 'r') as f:
                data = json.load(f)
                return set(data.get('synced', []))
        return set()

    def save_synced_items(self):
        """Save set of synced item IDs."""
        with open(SYNCED_ITEMS_FILE, 'w') as f:
            json.dump({
                'synced': list(self.synced_items),
                'last_sync': datetime.now().isoformat()
            }, f, indent=2)

    def authenticate(self):
        """Authenticate with Google Tasks API."""
        creds = None

        # Load existing token
        if TOKEN_FILE.exists():
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                if not CREDENTIALS_FILE.exists():
                    print("\n❌ ERROR: credentials.json not found!")
                    print("Please follow the setup instructions in README.md")
                    return False

                print("\n🔐 Opening browser for Google authentication...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE), SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials
            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('tasks', 'v1', credentials=creds)
        print("✅ Authenticated with Google Tasks")
        return True

    def get_or_create_task_lists(self):
        """Get or create all configured task lists."""
        try:
            # List all existing task lists
            results = self.service.tasklists().list().execute()
            existing_lists = {tl['title']: tl['id'] for tl in results.get('items', [])}

            # Get list names from config (support both old and new format)
            if 'task_lists' in self.config:
                list_names = list(self.config['task_lists'].keys())
            else:
                # Old format fallback
                list_names = [self.config.get('task_list_name', 'Granola Action Items')]

            # Create or get each list
            for list_name in list_names:
                if list_name in existing_lists:
                    self.task_list_ids[list_name] = existing_lists[list_name]
                    print(f"✅ Using task list: {list_name}")
                else:
                    # Create new list
                    new_list = {'title': list_name}
                    result = self.service.tasklists().insert(body=new_list).execute()
                    self.task_list_ids[list_name] = result['id']
                    print(f"✅ Created new task list: {list_name}")

        except HttpError as error:
            print(f"❌ Error getting/creating task lists: {error}")

    def determine_task_list(self, action_item: Dict) -> str:
        """Determine which task list this action item should go to."""
        # If no routing config, use default
        if 'task_lists' not in self.config:
            return self.config.get('task_list_name', 'Granola Action Items')

        meeting_title = action_item.get('meeting_title', '')
        meeting_date = action_item.get('meeting_date', '')

        # Check rules for each task list
        for list_name, list_config in self.config['task_lists'].items():
            rules = list_config.get('rules', [])

            for rule in rules:
                rule_type = rule.get('type')
                rule_value = rule.get('value')

                # Check meeting title contains
                if rule_type == 'meeting_title_contains':
                    if any(keyword.lower() in meeting_title.lower() for keyword in rule_value):
                        return list_name

                # Default rule (catch-all)
                elif rule_type == 'default':
                    continue  # Will use this if no other rules match

        # If no rules matched, return the first default list or fallback
        for list_name, list_config in self.config['task_lists'].items():
            if any(r.get('type') == 'default' for r in list_config.get('rules', [])):
                return list_name

        # Final fallback
        return list(self.config['task_lists'].keys())[0]

    def parse_granola_cache(self) -> List[Dict]:
        """Parse Granola cache and extract action items."""
        if not GRANOLA_CACHE.exists():
            print(f"❌ Granola cache not found at: {GRANOLA_CACHE}")
            return []

        try:
            with open(GRANOLA_CACHE, 'r') as f:
                data = json.load(f)

            # Parse the nested JSON string
            cache_data = json.loads(data['cache'])
            state = cache_data.get('state', {})
            documents = state.get('documents', {})
            all_panels = state.get('documentPanels', {})

            action_items = []
            seen_ids = set()  # Track IDs to prevent duplicates in this run

            # Extract action items from ALL document panel groups
            # Panels can be stored under '' or under document IDs
            for panel_group_key, panels in all_panels.items():
                if not isinstance(panels, dict):
                    continue

                for panel_id, panel in panels.items():
                    content = panel.get('content', {})
                    document_id = panel.get('document_id')
                    document = documents.get(document_id, {})

                    meeting_title = document.get('title', 'Untitled Meeting')
                    meeting_date = document.get('created_at', '')

                    # Extract action items from panel content
                    items = self.extract_action_items_from_content(
                        content, meeting_title, meeting_date, panel_id
                    )

                    # Deduplicate within this parsing run
                    for item in items:
                        if item['id'] not in seen_ids:
                            seen_ids.add(item['id'])
                            action_items.append(item)

            return action_items

        except Exception as e:
            print(f"❌ Error parsing Granola cache: {e}")
            import traceback
            traceback.print_exc()
            return []

    def extract_action_items_from_content(
        self, content: Dict, meeting_title: str, meeting_date: str, panel_id: str
    ) -> List[Dict]:
        """Extract action items from panel content structure."""
        action_items = []

        # Process top-level items sequentially to track sections
        if not isinstance(content, dict) or 'content' not in content:
            return action_items

        in_action_section = False

        for item in content.get('content', []):
            item_type = item.get('type')

            # Check if this is a heading with action item keywords
            if item_type == 'heading':
                heading_text = self.extract_text_from_node(item)
                if any(keyword.lower() in heading_text.lower()
                       for keyword in self.config['keywords']):
                    in_action_section = True
                else:
                    in_action_section = False

            # Extract list items from action sections
            elif in_action_section and item_type == 'bulletList':
                # Process all list items in this bullet list
                for list_item in item.get('content', []):
                    if list_item.get('type') == 'listItem':
                        item_text = self.extract_text_from_node(list_item)
                        if item_text.strip():
                            # Check if assigned to me
                            is_mine = any(keyword.lower() in item_text.lower()
                                        for keyword in self.config['assignee_keywords'])

                            # Create unique ID based on document and content
                            # This prevents duplicates if same meeting has multiple panels
                            item_id = f"{meeting_title}:{meeting_date}:{hash(item_text)}"

                            action_items.append({
                                'id': item_id,
                                'text': item_text.strip(),
                                'meeting_title': meeting_title,
                                'meeting_date': meeting_date,
                                'is_mine': is_mine
                            })

        return action_items

    def extract_text_from_node(self, node: Dict) -> str:
        """Extract plain text from a content node."""
        if not isinstance(node, dict):
            return ""

        text_parts = []

        if node.get('type') == 'text':
            return node.get('text', '')

        if 'content' in node:
            for child in node.get('content', []):
                text_parts.append(self.extract_text_from_node(child))

        return ' '.join(text_parts)

    def create_task(self, action_item: Dict) -> bool:
        """Create a task in Google Tasks."""
        try:
            # Format task
            task_title = action_item['text'][:1024]  # Google Tasks title limit
            task_notes = f"From meeting: {action_item['meeting_title']}\n"
            task_notes += f"Date: {action_item['meeting_date'][:10]}"

            task = {
                'title': task_title,
                'notes': task_notes
            }

            result = self.service.tasks().insert(
                tasklist=self.default_list_id,
                body=task
            ).execute()

            print(f"✅ Created task: {task_title[:60]}...")
            return True

        except HttpError as error:
            print(f"❌ Error creating task: {error}")
            return False

    def sync(self):
        """Main sync function."""
        print("\n" + "="*60)
        print(f"🔄 Starting sync at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)

        # Parse Granola data
        action_items = self.parse_granola_cache()
        print(f"\n📋 Found {len(action_items)} total action items")

        # Filter out already synced items
        new_items = [item for item in action_items
                    if item['id'] not in self.synced_items]

        if not new_items:
            print("✅ No new action items to sync")
            return

        print(f"📝 {len(new_items)} new action items to sync")

        # Create tasks
        created_count = 0
        for item in new_items:
            prefix = "👤" if item['is_mine'] else "👥"
            print(f"\n{prefix} {item['text'][:80]}")
            print(f"   From: {item['meeting_title']}")

            if self.create_task(item):
                self.synced_items.add(item['id'])
                created_count += 1

        # Save synced items
        self.save_synced_items()

        print("\n" + "="*60)
        print(f"✅ Sync complete! Created {created_count} new tasks")
        print("="*60)

    def run_once(self):
        """Run sync once and exit."""
        if not self.authenticate():
            return

        self.default_list_id = self.get_or_create_task_list()
        if not self.default_list_id:
            return

        self.sync()

    def run_monitor(self):
        """Run in monitoring mode - watch for changes."""
        if not self.authenticate():
            return

        self.default_list_id = self.get_or_create_task_list()
        if not self.default_list_id:
            return

        # Initial sync
        self.sync()

        # Setup file watcher
        print("\n👀 Monitoring Granola for changes...")
        print("Press Ctrl+C to stop\n")

        event_handler = GranolaCacheHandler(self.sync)
        observer = Observer()
        observer.schedule(
            event_handler,
            str(GRANOLA_CACHE.parent),
            recursive=False
        )
        observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            print("\n👋 Stopped monitoring")

        observer.join()


def main():
    """Main entry point."""
    import sys

    print("\n🎯 Granola → Google Tasks Sync\n")

    syncer = GranolaTasksSync()

    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        syncer.run_once()
    else:
        syncer.run_monitor()


if __name__ == '__main__':
    main()
