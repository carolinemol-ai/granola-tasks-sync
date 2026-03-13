# Google Cloud API Setup - Visual Guide

## Step 1: Create Project ✅

URL: https://console.cloud.google.com/projectcreate

1. Project name: **Granola Tasks Sync**
2. Click **Create**
3. Wait for project to be created (10 seconds)

---

## Step 2: Enable Google Tasks API ✅

URL: https://console.cloud.google.com/apis/library/tasks.googleapis.com

1. Make sure your new project is selected (top left dropdown)
2. Click **Enable**
3. Wait for it to enable

---

## Step 3: Configure OAuth Consent Screen ✅

URL: https://console.cloud.google.com/apis/credentials/consent

1. Select **External**
2. Click **Create**
3. Fill in:
   - App name: **Granola Tasks Sync**
   - User support email: **[your email]**
   - Developer contact email: **[your email]**
4. Click **Save and Continue**
5. On "Scopes" page: Click **Save and Continue**
6. On "Test users" page: Click **Save and Continue**
7. On "Summary" page: Click **Back to Dashboard**

---

## Step 4: Create OAuth Credentials ✅

URL: https://console.cloud.google.com/apis/credentials

1. Click **+ Create Credentials** (top of page)
2. Select **OAuth client ID**
3. Application type: **Desktop app**
4. Name: **Granola Tasks**
5. Click **Create**
6. In the popup, click **Download JSON** (download icon)
7. File will download to your Downloads folder

---

## Step 5: Move Credentials ✅

Open Terminal and run:

```bash
mv ~/Downloads/client_secret_*.json ~/granola-tasks-sync/credentials.json
```

Or just let me know and I'll do this for you!

---

## All Done! 🎉

Once credentials.json is in place, we can run the first sync!
