#!/usr/bin/env python3
"""Debug version to see what's being parsed."""

import json
from pathlib import Path

GRANOLA_CACHE = Path.home() / "Library/Application Support/Granola/cache-v3.json"

with open(GRANOLA_CACHE, 'r') as f:
    data = json.load(f)

cache_data = json.loads(data['cache'])
state = cache_data.get('state', {})
documents = state.get('documents', {})
panels = state.get('documentPanels', {}).get('', {})

print(f"Found {len(panels)} panels\n")

for panel_id, panel in panels.items():
    document_id = panel.get('document_id')
    document = documents.get(document_id, {})
    meeting_title = document.get('title', 'Untitled')

    print(f"\n{'='*60}")
    print(f"Meeting: {meeting_title}")
    print(f"Panel ID: {panel_id}")

    # Get panel content
    content = panel.get('content', {})
    print(f"Content keys: {content.keys() if isinstance(content, dict) else 'Not a dict'}")

    # Pretty print first level of content
    if isinstance(content, dict) and 'content' in content:
        print(f"\nTop level has {len(content.get('content', []))} items")
        for i, item in enumerate(content.get('content', [])[:3]):
            print(f"  Item {i}: type={item.get('type')}")
            if item.get('type') == 'heading':
                # Try to extract text
                heading_content = item.get('content', [])
                if heading_content:
                    heading_text = ' '.join([c.get('text', '') for c in heading_content if c.get('type') == 'text'])
                    print(f"    Heading text: {heading_text}")
