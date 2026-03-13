#!/bin/bash
cd "$(dirname "$0")"
clear

echo "🔄 Granola Enhancement Helper"
echo "======================================"
echo ""

# Check which meetings need enhancement
python3 << 'EOF'
import json
from pathlib import Path

GRANOLA_CACHE = Path.home() / "Library/Application Support/Granola/cache-v3.json"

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
    has_panel = any(p.get('document_id') == doc_id for p in panels.values())

    if not has_panel and title and title != "Untitled meeting":
        unenhanced.append((date, title))

if not unenhanced:
    print("✅ All meetings are already enhanced!\n")
else:
    print(f"📋 Found {len(unenhanced)} meetings that need enhancement:\n")
    for date, title in sorted(unenhanced):
        print(f"  • {date} - {title}")
    print("")

# Always show count
print(f"Total meetings needing enhancement: {len(unenhanced)}")
EOF

echo ""
echo "======================================"
echo ""
echo "📝 What to do:"
echo ""
echo "1. Open Granola app"
echo "2. For each meeting above, click 'Enhance Notes'"
echo "3. Come back here and press ENTER"
echo ""
echo "I'll then sync all enhanced meetings to Google Tasks!"
echo ""
echo "Press ENTER when you're done enhancing..."
read

echo ""
echo "🔄 Syncing to Google Tasks..."
python3 granola_tasks_sync.py --once

echo ""
echo "Press ENTER to close..."
read
