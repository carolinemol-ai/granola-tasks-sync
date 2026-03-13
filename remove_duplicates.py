#!/usr/bin/env python3
"""Remove duplicate tasks from Google Tasks lists."""

import pickle
from pathlib import Path
from googleapiclient.discovery import build
from collections import defaultdict

TOKEN_FILE = Path(__file__).parent / "token.pickle"

# Load credentials
with open(TOKEN_FILE, 'rb') as token:
    creds = pickle.load(token)

service = build('tasks', 'v1', credentials=creds)

# Get all task lists
results = service.tasklists().list().execute()
task_lists = results.get('items', [])

print("🔍 Searching for duplicate tasks...\n")

total_deleted = 0

for task_list in task_lists:
    list_name = task_list['title']
    list_id = task_list['id']

    # Get all tasks in this list
    tasks_result = service.tasks().list(tasklist=list_id).execute()
    tasks = tasks_result.get('items', [])

    if not tasks:
        continue

    print(f"📋 {list_name}: {len(tasks)} tasks")

    # Group tasks by their content (title + notes)
    task_groups = defaultdict(list)
    for task in tasks:
        title = task.get('title', '')
        notes = task.get('notes', '')
        key = f"{title}||{notes}"
        task_groups[key].append(task)

    # Find duplicates (groups with more than one task)
    duplicates_found = False
    for key, group in task_groups.items():
        if len(group) > 1:
            if not duplicates_found:
                print(f"\n  🔄 Found duplicates in '{list_name}':")
                duplicates_found = True

            title = group[0].get('title', 'Untitled')
            print(f"    • {title[:60]}... ({len(group)} copies)")

            # Keep the first one, delete the rest
            for duplicate_task in group[1:]:
                service.tasks().delete(
                    tasklist=list_id,
                    task=duplicate_task['id']
                ).execute()
                total_deleted += 1

            print(f"      ✅ Kept 1, deleted {len(group) - 1}")

    if not duplicates_found:
        print("  ✅ No duplicates found")

print(f"\n{'='*60}")
if total_deleted > 0:
    print(f"✅ Done! Removed {total_deleted} duplicate tasks")
else:
    print("✅ No duplicates found - your task lists are clean!")
print(f"{'='*60}\n")
