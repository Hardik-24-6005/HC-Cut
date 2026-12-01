# HC-Cut to YouTube Automated Batch Uploader

This system allows you to select generated clips in your **HC-Cut** dashboard and have them automatically uploaded to your **YouTube Channel** one-by-one with baked-in captions, titles, descriptions, hashtags, audience preferences, and public visibility.

---

## ⚡ 1-Click Quick Start (No Manual Commands Needed)

You don't need to type terminal commands every time. We created an executable launcher script:

### Method A: Run with One Click (Terminal / Desktop)
Simply execute:
```bash
./youtube_uploader/start_uploader.sh
```
*(Or double-click `start_uploader.sh` in macOS Finder).*

**What this 1-click launcher does automatically:**
1. Verifies if the HC-Cut local server (`http://127.0.0.1:8765`) is running (starts it automatically if it's closed).
2. Launches the automated Google Chrome session with persistent login memory.
3. Opens **Tab 1: HC-Cut Dashboard** and **Tab 2: YouTube Studio**.

---

## 📖 Step-by-Step Guide for Any AI Agent or User

### Step 1: Open the Uploader
Run:
```bash
cd <your HC-Cut folder>
./.venv/bin/python youtube_uploader/run_browser_automation.py
```
*(Or run `youtube_uploader/start_uploader.sh`).*

### Step 2: One-Time Google / YouTube Sign-In
- When the automated Chrome window appears, **Tab 2** will be on YouTube Studio.
- If you are not signed in, sign in to your channel (**GamezAdict**) once.
- *Your login session is saved permanently inside `youtube_uploader/chrome_profile`*, so you won't need to log in again.

### Step 3: Select Clips & Upload
1. In **Tab 1 (HC-Cut)**, browse your clips.
2. Tick the checkboxes on the clips you want to post.
3. In the floating bottom bar, click the red **YouTube Upload** button.

### Step 4: Full Automation in Action
The script takes over automatically:
- Switches to **Tab 2 (YouTube Studio)**.
- Clicks **Create** ➔ **Upload videos**.
- Locates the `.mp4` video files with baked captions from `data/users/...` on your disk and attaches them.
- Fills in the **Title** (viral click-worthy title) and comprehensive **Description** (summary, lyrics/dialogue, hashtags).
- Automatically attaches the generated **Thumbnail Image** (`.jpg`) for the clip.
- Automatically selects the matching **Playlist** (e.g. Game or Video title).
- Selects **"No, it's not made for kids"**.
- Steps through the YouTube wizard steps.
- Selects **Public** visibility.
- Clicks **Publish**.
- Repeats for the next selected clip until the queue is finished!

---

## 🛠 Project Architecture & File References

| File | Purpose |
|---|---|
| [`youtube_uploader/start_uploader.sh`](../youtube_uploader/start_uploader.sh) | **1-Click launcher** that boots HC-Cut if needed and starts the uploader. |
| [`youtube_uploader/run_browser_automation.py`](../youtube_uploader/run_browser_automation.py) | Playwright automation that coordinates Tab 1 (HC-Cut) and Tab 2 (YouTube Studio). |
| [`public/index.html`](../public/index.html) | Contains the red `YouTube Upload` button in HC-Cut's selection bar (`drawSelBar`). |
| [`youtube_uploader/chrome_profile/`](../youtube_uploader/chrome_profile/) | Preserves your YouTube channel login so you never have to sign in twice. |

---

## 💡 Notes for Other Chats / AI Assistants
- HC-Cut stores clips under: `data/users/u_local/jobs/<job_id>/clips/<clip_id>.mp4`.
- Captions are already burned into the exported `.mp4` by HC-Cut during render (`render.py`).
- The selection bar in `public/index.html` signals the automation script via `localStorage.getItem("hccut_yt_upload_queue")`.
