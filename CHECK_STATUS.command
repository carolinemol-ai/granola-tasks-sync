#!/bin/bash
clear

echo "🎯 Granola → Google Tasks Sync - Status Check"
echo "=============================================="
echo ""

# Check if process is running
PID=$(launchctl list | grep com.granola.tasks.sync | awk '{print $1}')

if [ "$PID" = "-" ] || [ -z "$PID" ]; then
    echo "❌ Sync is NOT running"
    echo ""
    echo "To start it, run:"
    echo "  launchctl load ~/Library/LaunchAgents/com.granola.tasks.sync.plist"
else
    echo "✅ Sync is RUNNING (PID: $PID)"
    echo ""
    echo "📊 Recent activity:"
    echo ""

    if [ -f ~/granola-tasks-sync/output.log ] && [ -s ~/granola-tasks-sync/output.log ]; then
        echo "Last 10 lines from output.log:"
        tail -10 ~/granola-tasks-sync/output.log
    else
        echo "  (Monitoring in background, no recent syncs)"
    fi

    echo ""
    echo "📝 Synced items:"
    if [ -f ~/granola-tasks-sync/synced_items.json ]; then
        python3 -c "import json; data=json.load(open('$HOME/granola-tasks-sync/synced_items.json')); print(f'  Total synced: {len(data.get(\"synced\", []))} items'); print(f'  Last sync: {data.get(\"last_sync\", \"Never\")}')"
    else
        echo "  No items synced yet"
    fi
fi

echo ""
echo "=============================================="
echo ""
echo "Commands:"
echo "  - View live log: tail -f ~/granola-tasks-sync/output.log"
echo "  - View tasks: open https://tasks.google.com"
echo "  - Stop sync: launchctl unload ~/Library/LaunchAgents/com.granola.tasks.sync.plist"
echo ""
echo "Press ENTER to close..."
read
