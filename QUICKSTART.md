# Quick Start Guide

Follow these steps to get your Granola → Google Tasks sync running in 10 minutes!

## Step 1: Install Dependencies (2 min)

```bash
cd ~/granola-tasks-sync
./setup.sh
```

If you don't have `credentials.json` yet, continue to Step 2.

## Step 2: Get Google API Credentials (5 min)

### Visual Guide:

1. **Open** [Google Cloud Console](https://console.cloud.google.com/)

2. **Create Project**
   - Click "Select a project" → "New Project"
   - Name: "Granola Tasks Sync"
   - Click "Create"

3. **Enable API**
   - Go to "APIs & Services" → "Library"
   - Search "Google Tasks API"
   - Click it, then click "Enable"

4. **Configure OAuth Consent**
   - Go to "APIs & Services" → "OAuth consent screen"
   - Choose "External" → "Create"
   - Fill in:
     - App name: "Granola Tasks Sync"
     - User support email: [your email]
     - Developer email: [your email]
   - Click "Save and Continue" (3 times)
   - Click "Back to Dashboard"

5. **Create Credentials**
   - Go to "APIs & Services" → "Credentials"
   - Click "+ Create Credentials" → "OAuth client ID"
   - Application type: "Desktop app"
   - Name: "Granola Tasks"
   - Click "Create"
   - Click "Download JSON"
   - Save to Downloads

6. **Move Credentials**
   ```bash
   mv ~/Downloads/client_secret_*.json ~/granola-tasks-sync/credentials.json
   ```

## Step 3: First Sync (2 min)

```bash
cd ~/granola-tasks-sync
python3 granola_tasks_sync.py --once
```

What happens:
1. Browser opens for Google login
2. Click "Allow" to grant access to Google Tasks
3. Script scans your Granola meetings
4. Creates tasks for action items found
5. Shows summary

## Step 4: Enable Auto-Sync (1 min)

For fully automated background sync:

```bash
python3 granola_tasks_sync.py
```

Leave this running in a terminal, or:

### Make it run at startup:

```bash
# Create launch agent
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

# Load it
launchctl load ~/Library/LaunchAgents/com.granola.tasks.sync.plist

# Check it's running
launchctl list | grep granola
```

## Done! 🎉

Your action items will now automatically sync from Granola to Google Tasks!

## What Gets Synced?

The script looks for sections like:
- "Next Steps"
- "Action Items"
- "To Do"
- "TODO"
- "Follow up"

And creates Google Tasks for items in those sections.

## Customize

Edit `config.json` to:
- Change task list name
- Add custom keywords
- Modify assignee detection

## View Your Tasks

- **Web**: [tasks.google.com](https://tasks.google.com)
- **Mobile**: Google Tasks app (iOS/Android)
- **Gmail**: Right sidebar

## Tips

1. **Test with one meeting first**: Run `--once` after a meeting to see what gets synced

2. **Structure your notes**: Use "Next Steps" headings in Granola for best results

3. **Assign tasks clearly**: Mention "Caroline" or "I will" to mark tasks as yours

4. **Check logs**: If using LaunchAgent, check `output.log` and `error.log`

## Questions?

See `README.md` for detailed documentation and troubleshooting.
