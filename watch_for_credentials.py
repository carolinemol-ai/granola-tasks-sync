#!/usr/bin/env python3
"""Watch Downloads folder for Google credentials and move them automatically."""

import time
import shutil
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"
TARGET = Path.home() / "granola-tasks-sync" / "credentials.json"

print("👀 Watching Downloads folder for Google credentials...")
print("   (Waiting for client_secret_*.json file)")
print("")
print("Complete these steps in your browser:")
print("1. Create project (already opened)")
print("2. Enable Google Tasks API")
print("3. Configure OAuth consent screen")
print("4. Create OAuth credentials and DOWNLOAD JSON")
print("")
print("Press Ctrl+C to stop watching")
print("")

last_files = set(DOWNLOADS.glob("client_secret_*.json"))

try:
    while True:
        current_files = set(DOWNLOADS.glob("client_secret_*.json"))
        new_files = current_files - last_files

        if new_files:
            # Found a new credentials file!
            cred_file = sorted(new_files, key=lambda p: p.stat().st_mtime)[-1]
            print(f"\n✅ Found credentials: {cred_file.name}")
            print(f"   Moving to: {TARGET}")

            shutil.copy(cred_file, TARGET)
            print(f"✅ Credentials installed!")
            print("")
            print("="*60)
            print("🎉 Setup complete! Ready to sync.")
            print("="*60)
            break

        last_files = current_files
        time.sleep(2)

except KeyboardInterrupt:
    print("\n\n⏸️  Stopped watching")
