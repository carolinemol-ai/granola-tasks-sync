#!/usr/bin/env python3
"""Clean up all tasks in the Granola Action Items list."""

import pickle
from pathlib import Path
from googleapiclient.discovery import build

TOKEN_FILE = Path(__file__).parent / "token.pickle"

# Load credentials
with open(TOKEN_FILE, 'rb') as token:
    creds = pickle.load(token)

service = build('tasks', 'v1', credentials=creds)

# Find the Granola Action Items list
results = service.tasklists().list().execute()
task_lists = results.get('items', [])

granola_list_id = None
for task_list in task_lists:
    if task_list['title'] == 'Granola Action Items':
        granola_list_id = task_list['id']
        break

if not granola_list_id:
    print("No 'Granola Action Items' list found!")
    exit(1)

print(f"Found list: Granola Action Items (ID: {granola_list_id})")

# Get all tasks
tasks_result = service.tasks().list(tasklist=granola_list_id).execute()
tasks = tasks_result.get('items', [])

print(f"\nFound {len(tasks)} tasks to delete")
print("\nDeleting tasks...")

for i, task in enumerate(tasks, 1):
    title = task.get('title', 'Untitled')
    print(f"  [{i}/{len(tasks)}] Deleting: {title[:60]}...")
    service.tasks().delete(tasklist=granola_list_id, task=task['id']).execute()

print(f"\n✅ Deleted all {len(tasks)} tasks!")
print("\nNow run the sync again to recreate them without duplicates:")
print("  cd ~/granola-tasks-sync && python3 granola_tasks_sync.py --once")
