#!/bin/bash
cd "$(dirname "$0")"
clear

echo "🎯 Granola → Google Tasks - First Sync"
echo "======================================"
echo ""
echo "This will:"
echo "1. Open your browser for Google authentication"
echo "2. Scan your Granola meetings"
echo "3. Create tasks in Google Tasks"
echo ""
echo "Press ENTER to start..."
read

python3 granola_tasks_sync.py --once

echo ""
echo "Press ENTER to close..."
read
