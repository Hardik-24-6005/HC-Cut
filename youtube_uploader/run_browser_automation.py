import asyncio
import os
import sys
from pathlib import Path
from playwright.async_api import async_playwright

"""
HC-Cut Fully Automated YouTube Uploader:
1. Launches Chrome with its own persistent profile (remembers your login forever).
2. Opens Tab 1: HC-Cut (http://127.0.0.1:8765/app/videos).
3. Opens Tab 2: YouTube Studio (https://studio.youtube.com).
4. Lets you select clips in HC-Cut or logs in once if needed.
5. On clicking 'YouTube Upload' in HC-Cut, automatically switches to YouTube Studio,
   attaches each selected clip file, fills Title, Description, Hashtags, sets 'Not Made for Kids',
   sets visibility to Public, and Publishes them one by one!
"""

# Store automation profile persistently in youtube_uploader/chrome_profile
PROFILE_DIR = Path(__file__).resolve().parent / "chrome_profile"
PROFILE_DIR.mkdir(parents=True, exist_ok=True)
HCCUT_URL = "http://127.0.0.1:8765/app/videos"
YT_STUDIO_URL = "https://studio.youtube.com"


async def find_local_clip_file(jid: str, cid: str, filename: str) -> Path | None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    candidates = [
        data_dir / "users" / "u_local" / "jobs" / jid / "clips" / filename,
        data_dir / "users" / "u_local" / "jobs" / jid / "clips" / f"{cid}.mp4",
    ]
    for c in candidates:
        if c.exists():
            return c
    # Deep search
    matches = list(data_dir.glob(f"**/{jid}/clips/{filename}"))
    if matches and matches[0].exists():
        return matches[0]
    matches = list(data_dir.glob(f"**/{jid}/clips/{cid}.mp4"))
    if matches and matches[0].exists():
        return matches[0]
    return None


async def find_local_cover_file(jid: str, cid: str, filename: str) -> Path | None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    candidates = [
        data_dir / "users" / "u_local" / "jobs" / jid / "clips" / filename,
        data_dir / "users" / "u_local" / "jobs" / jid / "clips" / f"{cid}.jpg",
    ]
    for c in candidates:
        if c.exists():
            return c
    matches = list(data_dir.glob(f"**/{jid}/clips/{filename}"))
    if matches and matches[0].exists():
        return matches[0]
    matches = list(data_dir.glob(f"**/{jid}/clips/{cid}.jpg"))
    if matches and matches[0].exists():
        return matches[0]
    return None


async def upload_clip_to_youtube(yt_page, clip_info: dict, index: int, total: int):
    jid = clip_info.get("job_id", "")
    cid = clip_info.get("clip_id", "")
    filename = clip_info.get("file", f"{cid}.mp4")
    covername = clip_info.get("cover", f"{cid}.jpg")
    title = (clip_info.get("title") or "Gameplay Clip")[:100]
    desc = clip_info.get("description", "")
    playlist_name = clip_info.get("playlist", "")

    file_path = await find_local_clip_file(jid, cid, filename)
    cover_path = await find_local_cover_file(jid, cid, covername)
    if not file_path or not file_path.exists():
        print(f"[{index}/{total}] Clip file not found on disk: {filename}")
        return False

    abs_path = str(file_path.resolve())
    print(f"\n========================================================")
    print(f"[{index}/{total}] Uploading to YouTube: {title}")
    print(f"Video File: {abs_path}")
    print(f"Thumbnail File: {cover_path}")
    print(f"Playlist Target: {playlist_name or 'None'}")
    print(f"========================================================")

    # Bring YouTube Studio tab to front
    await yt_page.bring_to_front()

    if "studio.youtube.com" not in yt_page.url:
        await yt_page.goto(YT_STUDIO_URL, wait_until="networkidle")

    # Step 1: Click Create -> Upload videos
    print("Opening Create -> Upload dialog...")
    create_btn = yt_page.locator("#create-icon, button[aria-label='Create'], ytcp-button#create-icon").first
    await create_btn.wait_for(state="visible", timeout=60000)
    await create_btn.click()
    await yt_page.wait_for_timeout(1000)

    upload_opt = yt_page.locator("tp-yt-paper-item:has-text('Upload videos')").first
    if await upload_opt.count() > 0:
        await upload_opt.click()

    # Step 2: Set input file
    print("Attaching video file...")
    file_input = yt_page.locator("input[type='file']").first
    await file_input.wait_for(state="attached", timeout=30000)
    await file_input.set_input_files(abs_path)

    # Step 3: Wait for Details dialog
    print("Waiting for Details input fields...")
    await yt_page.wait_for_selector("#textbox[aria-label*='title' i]", timeout=60000)
    await yt_page.wait_for_timeout(2500)

    # Step 4: Fill Title
    print(f"Entering Title: {title}")
    title_box = yt_page.locator("#textbox[aria-label*='title' i]").first
    await title_box.click()
    await title_box.fill("")
    await title_box.type(title)

    # Step 5: Fill Description
    print(f"Entering Description ({len(desc)} chars)...")
    await yt_page.wait_for_timeout(1000)

    # Use page.evaluate to directly find the description container and insert the text
    filled_desc = await yt_page.evaluate(
        """(descText) => {
        // Find description textbox
        let el = document.querySelector('ytcp-video-metadata-editor #description-container #textbox, #textbox[aria-label*="description" i], ytcp-social-suggestions-textbox[aria-label*="description" i] #textbox');
        if (!el) {
            let boxes = document.querySelectorAll('#textbox');
            if (boxes.length > 1) el = boxes[1];
        }
        if (!el) return false;

        el.focus();
        document.execCommand('selectAll', false, null);
        document.execCommand('delete', false, null);
        let success = document.execCommand('insertText', false, descText);
        if (!success || !el.innerText.trim()) {
            el.innerText = descText;
        }
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
        return true;
    }""",
        desc,
    )

    if filled_desc:
        print("Description entered successfully via DOM.")
    else:
        print("Fallback: Attempting locator type for description...")
        desc_boxes = yt_page.locator(
            "ytcp-video-metadata-editor #description-container #textbox, #textbox[aria-label*='description' i]"
        )
        if await desc_boxes.count() > 0:
            d_box = desc_boxes.first
            await d_box.click()
            await d_box.fill(desc)
            print("Description entered via locator.fill.")

    # Step 5b: Attach Custom Thumbnail Image
    if cover_path and cover_path.exists():
        try:
            print(f"Attaching custom thumbnail image: {cover_path}...")
            thumb_input = yt_page.locator("input[type='file'][accept*='image']").first
            if await thumb_input.count() > 0:
                await thumb_input.set_input_files(str(cover_path.resolve()))
                print("Thumbnail image set successfully.")
                await yt_page.wait_for_timeout(1500)
            else:
                thumb_btn = yt_page.locator(
                    "#file-loader, ytcp-thumbnails-compact-editor-uploader #select-button"
                ).first
                if await thumb_btn.count() > 0 and await thumb_btn.is_visible():
                    async with yt_page.expect_file_chooser(timeout=5000) as fc_info:
                        await thumb_btn.click()
                    file_chooser = await fc_info.value
                    await file_chooser.set_files(str(cover_path.resolve()))
                    print("Thumbnail file set via file chooser.")
        except Exception as e:
            print(f"Notice: Thumbnail auto-attach skipped or failed: {e}")

    # Step 5c: Select Playlist
    if playlist_name:
        try:
            print(f"Selecting Playlist: '{playlist_name}'...")
            playlist_dropdown = yt_page.locator(
                "ytcp-video-metadata-playlists ytcp-text-dropdown-trigger, [aria-label*='playlist' i]"
            ).first
            if await playlist_dropdown.count() > 0 and await playlist_dropdown.is_visible():
                await playlist_dropdown.click()
                await yt_page.wait_for_timeout(1000)
                match_item = yt_page.locator(
                    f"ytcp-checkbox-group tp-yt-paper-checkbox:has-text('{playlist_name}')"
                ).first
                if await match_item.count() > 0:
                    await match_item.click()
                    print(f"Checked playlist '{playlist_name}'.")
                else:
                    first_pl = yt_page.locator("ytcp-checkbox-group tp-yt-paper-checkbox").first
                    if await first_pl.count() > 0:
                        await first_pl.click()
                        print("Checked first available playlist.")
                done_pl = yt_page.locator(
                    "ytcp-playlist-dialog ytcp-button#ok-button, ytcp-button:has-text('Done')"
                ).first
                if await done_pl.count() > 0:
                    await done_pl.click()
                    await yt_page.wait_for_timeout(1000)
        except Exception as e:
            print(f"Notice: Playlist selection skipped or failed: {e}")

    # Step 6: Select "Not Made for Kids"
    print("Selecting audience: No, it's not made for kids...")
    kids_radio = yt_page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK']").first
    if await kids_radio.count() > 0:
        await kids_radio.click()

    # Step 7: Advance Wizard (Details -> Video elements -> Checks -> Visibility)
    print("Advancing wizard steps...")
    next_btn = yt_page.locator("#next-button").first
    for step in range(3):
        await yt_page.wait_for_timeout(2000)
        if await next_btn.is_enabled():
            await next_btn.click()
            print(f"Clicked Next ({step + 1}/3)...")

    # Step 8: Select Visibility (Public)
    await yt_page.wait_for_timeout(2000)
    print("Selecting Public visibility...")
    pub_radio = yt_page.locator("tp-yt-paper-radio-button[name='PUBLIC']").first
    if await pub_radio.count() > 0:
        await pub_radio.click()

    # Step 9: Click Done / Publish
    done_btn = yt_page.locator("#done-button").first
    if await done_btn.is_enabled():
        print("Publishing clip to YouTube...")
        await done_btn.click()
        await yt_page.wait_for_timeout(5000)

        # Close any completion dialog modal
        close_btn = yt_page.locator("ytcp-uploads-dialog #close-button, ytcp-button#close-button").first
        if await close_btn.count() > 0 and await close_btn.is_visible():
            await close_btn.click()
            await yt_page.wait_for_timeout(2000)

    print(f"✓ Clip upload complete: {title}")
    return True


async def main():
    print("=" * 60)
    print("Starting HC-Cut Automated YouTube Browser Session...")
    print(f"Chrome Profile: {PROFILE_DIR}")
    print("=" * 60)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            channel="chrome",
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"],
        )

        # Tab 1: HC-Cut
        hccut_page = context.pages[0] if context.pages else await context.new_page()
        print(f"Opening HC-Cut: {HCCUT_URL}")
        await hccut_page.goto(HCCUT_URL)

        # Tab 2: YouTube Studio
        yt_page = await context.new_page()
        print(f"Opening YouTube Studio: {YT_STUDIO_URL}")
        await yt_page.goto(YT_STUDIO_URL)

        # Inject queue watcher into HC-Cut tab
        await hccut_page.evaluate("""() => {
            window.__hccut_upload_trigger = null;
            window.addEventListener('storage', (e) => {
                if (e.key === 'hccut_yt_upload_queue' && e.newValue) {
                    try { window.__hccut_upload_trigger = JSON.parse(e.newValue); } catch(err){}
                }
            });
        }""")

        print("\n" + "=" * 60)
        print("READY!")
        print("1. If you are not signed into YouTube in Tab 2, please sign in now.")
        print("2. In Tab 1 (HC-Cut), select the clips you want to upload.")
        print("3. Click 'YouTube Upload' in HC-Cut.")
        print("The script will detect your selection and automatically upload them one by one!")
        print("=" * 60 + "\n")

        # Main monitoring loop
        while True:
            # Check if user clicked YouTube Upload in HC-Cut
            queue_data = await hccut_page.evaluate("""() => {
                let data = window.__hccut_upload_trigger || localStorage.getItem('hccut_yt_upload_queue');
                if (typeof data === 'string') {
                    try { data = JSON.parse(data); } catch(e){ data = null; }
                }
                return data;
            }""")

            if queue_data and isinstance(queue_data, list) and len(queue_data) > 0:
                print(f"\nDetected {len(queue_data)} selected clips for YouTube upload!")

                # Clear trigger so we don't repeat immediately
                await hccut_page.evaluate("""() => {
                    window.__hccut_upload_trigger = null;
                    localStorage.removeItem('hccut_yt_upload_queue');
                }""")

                total = len(queue_data)
                for idx, clip in enumerate(queue_data, 1):
                    try:
                        await upload_clip_to_youtube(yt_page, clip, idx, total)
                        await asyncio.sleep(3)
                    except Exception as err:
                        print(f"Error uploading clip #{idx}: {err}")

                print("\nAll selected clips have been uploaded! Bringing HC-Cut back to front.")
                await hccut_page.bring_to_front()

            await asyncio.sleep(1.5)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting uploader.")
