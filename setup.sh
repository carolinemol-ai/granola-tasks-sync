#!/bin/bash

# Granola → Google Tasks Sync - Setup Script

echo "🎯 Granola → Google Tasks Sync Setup"
echo "===================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "   Install from: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Check for credentials
echo ""
if [ ! -f "credentials.json" ]; then
    echo "⚠️  credentials.json not found"
    echo ""
    echo "Next steps:"
    echo "1. Go to https://console.cloud.google.com/"
    echo "2. Create a new project"
    echo "3. Enable Google Tasks API"
    echo "4. Create OAuth 2.0 credentials (Desktop app)"
    echo "5. Download and save as credentials.json in this folder"
    echo ""
    echo "See README.md for detailed instructions"
    exit 1
fi

echo "✅ credentials.json found"

# Check Granola installation
echo ""
GRANOLA_CACHE="$HOME/Library/Application Support/Granola/cache-v3.json"
if [ ! -f "$GRANOLA_CACHE" ]; then
    echo "⚠️  Granola cache not found at:"
    echo "   $GRANOLA_CACHE"
    echo ""
    echo "Make sure:"
    echo "1. Granola is installed"
    echo "2. You've recorded at least one meeting"
    exit 1
fi

echo "✅ Granola installation found"

# Make script executable
chmod +x granola_tasks_sync.py

echo ""
echo "===================================="
echo "✅ Setup complete!"
echo ""
echo "Run your first sync:"
echo "  python3 granola_tasks_sync.py --once"
echo ""
echo "Start continuous monitoring:"
echo "  python3 granola_tasks_sync.py"
echo ""
