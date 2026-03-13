#!/usr/bin/env python3
"""
Auto-enhance Granola meetings and sync to Google Tasks.
Uses AppleScript to automate the Granola app.
"""

import json
import subprocess
import time
from pathlib import Path

GRANOLA_CACHE = Path.home() / "Library/Application Support/Granola/cache-v3.json"

def get_unenhanced_meetings():
    """Get list of meetings that need enhancement."""
    with open(GRANOLA_CACHE, 'r') as f:
        data = json.load(f)

    cache_data = json.loads(data['cache'])
    state = cache_data.get('state', {})
    documents = state.get('documents', {})
    panels = state.get('documentPanels', {}).get('', {})

    unenhanced = []

    for doc_id, doc in documents.items():
        title = doc.get('title', 'Untitled')
        date = doc.get('created_at', '')[:10]

        # Check if this document has an enhanced panel
        has_panel = any(p.get('document_id') == doc_id for p in panels.values())

        if not has_panel and title and title != "Untitled meeting":
            unenhanced.append({
                'id': doc_id,
                'title': title,
                'date': date
            })

    return unenhanced

def open_granola_meeting(meeting_title):
    """Open a specific meeting in Granola using AppleScript."""
    script = f'''
    tell application "Granola"
        activate
    end tell

    delay 1

    tell application "System Events"
        tell process "Granola"
            -- Try to search for the meeting
            keystroke "f" using {{command down}}
            delay 0.5
            keystroke "{meeting_title}"
            delay 1
            key code 36  -- Enter key
            delay 2
        end tell
    end tell
    '''

    try:
        subprocess.run(['osascript', '-e', script], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def click_enhance_notes():
    """Click the 'Enhance Notes' button in Granola."""
    script = '''
    tell application "System Events"
        tell process "Granola"
            -- Look for "Enhance" or "Enhance Notes" button
            try
                click button "Enhance Notes" of window 1
                return true
            on error
                try
                    click button "Enhance" of window 1
                    return true
                on error
                    -- Try clicking any button with "enhance" in accessibility description
                    set foundButton to false
                    repeat with btn in buttons of window 1
                        try
                            if description of btn contains "enhance" or description of btn contains "Enhance" then
                                click btn
                                set foundButton to true
                                exit repeat
                            end if
                        end try
                    end repeat
                    return foundButton
                end try
            end try
        end tell
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            check=False
        )
        return 'true' in result.stdout.lower()
    except:
        return False

def main():
    print("\n🔄 Auto-Enhance & Sync for Granola → Google Tasks\n")
    print("="*60)

    # Get unenhanced meetings
    unenhanced = get_unenhanced_meetings()

    if not unenhanced:
        print("\n✅ All meetings are already enhanced!")
        print("\nRunning sync...")
        subprocess.run([
            'python3',
            str(Path(__file__).parent / 'granola_tasks_sync.py'),
            '--once'
        ])
        return

    print(f"\n📋 Found {len(unenhanced)} meetings to enhance:\n")
    for meeting in unenhanced:
        print(f"  • {meeting['date']} - {meeting['title']}")

    print("\n" + "="*60)
    print("\n⚠️  This script will:")
    print("1. Open each meeting in Granola")
    print("2. Click 'Enhance Notes' button")
    print("3. Wait for enhancement to complete")
    print("4. Sync action items to Google Tasks")
    print("\n💡 Make sure Granola is open and you're logged in!")
    print("\nPress ENTER to start, or Ctrl+C to cancel...")
    input()

    # Process each meeting
    enhanced_count = 0
    for i, meeting in enumerate(unenhanced, 1):
        print(f"\n[{i}/{len(unenhanced)}] Processing: {meeting['title']}")
        print("  Opening in Granola...")

        if open_granola_meeting(meeting['title']):
            print("  Clicking 'Enhance Notes'...")
            time.sleep(2)

            if click_enhance_notes():
                print("  ✅ Enhancement triggered!")
                print("  ⏳ Waiting for processing (10 seconds)...")
                time.sleep(10)
                enhanced_count += 1
            else:
                print("  ⚠️  Could not find 'Enhance Notes' button")
                print("     (Meeting may already be enhanced or needs manual attention)")
        else:
            print("  ⚠️  Could not open meeting in Granola")

        # Brief pause between meetings
        if i < len(unenhanced):
            time.sleep(2)

    print("\n" + "="*60)
    print(f"\n✅ Enhanced {enhanced_count} out of {len(unenhanced)} meetings")

    if enhanced_count > 0:
        print("\n🔄 Running sync to create Google Tasks...")
        time.sleep(3)  # Give Granola time to save

        subprocess.run([
            'python3',
            str(Path(__file__).parent / 'granola_tasks_sync.py'),
            '--once'
        ])

    print("\n✅ All done!")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏸️  Cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
