#!/bin/bash

echo "🔐 Google Cloud API Credentials Setup"
echo "======================================"
echo ""
echo "I've opened Google Cloud Console in your browser."
echo "Follow these steps:"
echo ""

# Step 1
echo "📝 STEP 1: Create a Project"
echo "   1. You should see 'New Project' page"
echo "   2. Project name: Granola Tasks Sync"
echo "   3. Click 'Create'"
echo ""
read -p "Press ENTER when project is created..."

# Step 2
echo ""
echo "📝 STEP 2: Enable Google Tasks API"
sleep 1
open "https://console.cloud.google.com/apis/library/tasks.googleapis.com"
echo "   1. Browser opened to Google Tasks API page"
echo "   2. Click 'Enable'"
echo ""
read -p "Press ENTER when API is enabled..."

# Step 3
echo ""
echo "📝 STEP 3: Configure OAuth Consent Screen"
sleep 1
open "https://console.cloud.google.com/apis/credentials/consent"
echo "   1. Browser opened to OAuth consent screen"
echo "   2. Select 'External' and click 'Create'"
echo "   3. Fill in:"
echo "      - App name: Granola Tasks Sync"
echo "      - User support email: (your email)"
echo "      - Developer contact: (your email)"
echo "   4. Click 'Save and Continue' (3 times)"
echo "   5. Click 'Back to Dashboard'"
echo ""
read -p "Press ENTER when OAuth consent is configured..."

# Step 4
echo ""
echo "📝 STEP 4: Create OAuth Credentials"
sleep 1
open "https://console.cloud.google.com/apis/credentials"
echo "   1. Browser opened to Credentials page"
echo "   2. Click '+ Create Credentials'"
echo "   3. Select 'OAuth client ID'"
echo "   4. Application type: 'Desktop app'"
echo "   5. Name: Granola Tasks"
echo "   6. Click 'Create'"
echo "   7. Click 'Download JSON' (download icon)"
echo ""
read -p "Press ENTER when credentials are downloaded..."

# Step 5
echo ""
echo "📝 STEP 5: Move Credentials File"
echo ""

# Find the most recent client_secret file
DOWNLOADS="$HOME/Downloads"
CRED_FILE=$(ls -t "$DOWNLOADS"/client_secret_*.json 2>/dev/null | head -1)

if [ -z "$CRED_FILE" ]; then
    echo "⚠️  Could not find credentials file in Downloads"
    echo ""
    echo "Please manually move it:"
    echo "  mv ~/Downloads/client_secret_*.json ~/granola-tasks-sync/credentials.json"
else
    echo "Found: $(basename "$CRED_FILE")"
    cp "$CRED_FILE" ~/granola-tasks-sync/credentials.json
    echo "✅ Copied to ~/granola-tasks-sync/credentials.json"
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo ""
echo "Next step: Run the initial sync"
echo ""
