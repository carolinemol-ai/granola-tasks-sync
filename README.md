# Granola → Google Tasks Sync

Automatically sync action items from Granola meeting notes to Google Tasks for seamless project management.

## Features

- **Fully Automated**: Monitors Granola's local database for new meetings
- **Smart Extraction**: Automatically identifies action items from "Next Steps" and similar sections
- **Personal Assignment Detection**: Recognizes tasks assigned to you
- **Duplicate Prevention**: Tracks synced items to avoid duplicates
- **Real-time Monitoring**: Watches for changes and syncs immediately

## Quick Start

### 1. Install Dependencies

```bash
cd ~/granola-tasks-sync
pip3 install -r requirements.txt
```

### 2. Set Up Google Tasks API

#### Step 2a: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Name it "Granola Tasks Sync" or similar

#### Step 2b: Enable Google Tasks API

1. In your project, go to **APIs & Services** → **Library**
2. Search for "Google Tasks API"
3. Click **Enable**

#### Step 2c: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - User Type: **External**
   - App name: "Granola Tasks Sync"
   - User support email: Your email
   - Developer contact: Your email
   - Click **Save and Continue** through all screens
4. Back to Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: "Granola Tasks Desktop"
   - Click **Create**
5. **Download** the JSON file
6. Rename it to `credentials.json` and save it in this directory:
   ```bash
   mv ~/Downloads/client_secret_*.json ~/granola-tasks-sync/credentials.json
   ```

### 3. Run Initial Sync

```bash
cd ~/granola-tasks-sync
python3 granola_tasks_sync.py --once
```

This will:
- Open your browser for Google authentication (first time only)
- Scan existing Granola meetings
- Create tasks in Google Tasks
- Show you what was synced

### 4. Run Continuous Monitoring

For fully automated sync:

```bash
python3 granola_tasks_sync.py
```

This runs in the background and syncs automatically whenever Granola updates.

**To stop**: Press `Ctrl+C`

## Setting Up Auto-Start on Login

To make this run automatically when you start your Mac:

### Option 1: Using LaunchAgent (Recommended)

Create a launch agent file:

```bash
cat > ~/Library/LaunchAgents/com.granola.tasks.sync.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.granola.tasks.sync</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/Users/carolinemol/granola-tasks-sync/granola_tasks_sync.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/carolinemol/granola-tasks-sync/output.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/carolinemol/granola-tasks-sync/error.log</string>
</dict>
</plist>
EOF
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.granola.tasks.sync.plist
```

Check status:

```bash
launchctl list | grep granola
```

To stop/unload:

```bash
launchctl unload ~/Library/LaunchAgents/com.granola.tasks.sync.plist
```

### Option 2: Add to Login Items

1. Open **System Settings** → **General** → **Login Items**
2. Click the **+** button
3. Navigate to and select the script
4. It will run every time you log in

## Configuration

Edit `config.json` to customize:

```json
{
  "task_list_name": "Granola Action Items",
  "keywords": ["Next Steps", "Action Items", "To Do", "TODO", "Follow up"],
  "assignee_keywords": ["Caroline", "I will", "I'll", "my action"]
}
```

**Customize**:
- `task_list_name`: Name of the Google Tasks list to create
- `keywords`: Sections to scan for action items
- `assignee_keywords`: Words that indicate a task is assigned to you

## Usage Examples

### One-time sync
```bash
python3 granola_tasks_sync.py --once
```

### Continuous monitoring (recommended)
```bash
python3 granola_tasks_sync.py
```

## How It Works

1. **Monitors Granola**: Watches `~/Library/Application Support/Granola/cache-v3.json`
2. **Extracts Action Items**: Scans meeting panels for "Next Steps" sections
3. **Identifies Your Tasks**: Looks for keywords indicating tasks assigned to you
4. **Creates Google Tasks**: Adds new action items to your designated task list
5. **Tracks History**: Remembers synced items in `synced_items.json`

## Troubleshooting

### "credentials.json not found"
- Make sure you downloaded and renamed the OAuth credentials file
- It should be in `~/granola-tasks-sync/credentials.json`

### "Granola cache not found"
- Verify Granola is installed and you've created some meetings
- Check path: `~/Library/Application Support/Granola/cache-v3.json`

### Tasks aren't syncing
- Check that Granola meetings have "Next Steps" or similar sections
- Verify the keywords in `config.json` match your meeting note structure
- Run with `--once` to test manually

### Authentication errors
- Delete `token.pickle` and re-authenticate
- Verify the OAuth consent screen is configured correctly

### View sync history
```bash
cat synced_items.json
```

## Files

- `granola_tasks_sync.py` - Main script
- `credentials.json` - Google OAuth credentials (you create this)
- `token.pickle` - Stored authentication token (auto-generated)
- `config.json` - Configuration settings (auto-generated)
- `synced_items.json` - History of synced items (auto-generated)
- `output.log` / `error.log` - Logs (if using LaunchAgent)

## Privacy & Security

- All processing happens locally on your Mac
- Your Granola data never leaves your computer
- Only creates tasks in your Google Tasks account
- OAuth tokens stored locally in `token.pickle`

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review `error.log` if using LaunchAgent
3. Run manually with `--once` to see detailed output

## License

MIT License - Feel free to modify and use for your business!
