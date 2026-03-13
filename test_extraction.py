#!/usr/bin/env python3
"""Test script to verify action item extraction from Granola cache."""

import json
from pathlib import Path

# Load Granola cache
GRANOLA_CACHE = Path.home() / "Library/Application Support/Granola/cache-v3.json"

print("🧪 Testing Granola Action Item Extraction\n")
print("="*60)

if not GRANOLA_CACHE.exists():
    print("❌ Granola cache not found")
    exit(1)

with open(GRANOLA_CACHE, 'r') as f:
    data = json.load(f)

# Parse nested JSON
cache_data = json.loads(data['cache'])
state = cache_data.get('state', {})
documents = state.get('documents', {})
panels = state.get('documentPanels', {}).get('', {})

print(f"📊 Found {len(documents)} meetings")
print(f"📊 Found {len(panels)} panels\n")

# Show meetings with action items
for panel_id, panel in panels.items():
    document_id = panel.get('document_id')
    document = documents.get(document_id, {})
    meeting_title = document.get('title', 'Untitled')

    # Get panel content as string to inspect
    content = panel.get('content', {})

    # Check if panel has "Next Steps" or similar
    content_str = str(content)

    if any(keyword in content_str for keyword in ['Next Steps', 'Action Items', 'TODO', 'To Do']):
        print(f"\n✅ {meeting_title}")
        print(f"   Panel ID: {panel_id[:8]}...")
        print(f"   Has action items section: Yes")

        # Show a snippet
        if 'listItem' in content_str:
            print(f"   Contains list items: Yes")

print("\n" + "="*60)
print("\n💡 This shows which meetings have action items.")
print("   The full script will extract these and create Google Tasks.")
