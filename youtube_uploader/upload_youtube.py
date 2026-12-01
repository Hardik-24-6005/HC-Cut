import asyncio
import os
import sys
from pathlib import Path

"""
Automated YouTube Upload Automation using Playwright.
Uses your local Chrome profile so you are ALREADY logged in without Google bot detection blocks.

Requirements:
    pip install playwright
    playwright install chromium
"""

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("Playwright not found. Install it using:")
    print("pip install playwright && playwright install chromium")
    sys.exit(1)

# Default configuration - customize to your needs
VIDEO_FILE_PATH = ""  # e.g. "data/clips/my_clip.mp4"
TITLE = "Can You Clear This Board? 🧩 ArrowFlow: Path Puzzle Gameplay #Shorts"
DESCRIPTION = """Can you clear the board without losing a heart? ❤️
Download ArrowFlow FREE on Google Play!

#gaming #gameplay #puzzle #shorts"""
IS_MADE_FOR_KIDS = False
VISIBILITY = "PUBLIC"  # Options: "PUBLIC", "UNLISTED", "PRIVATE"

# Path to existing user Chrome profile to reuse existing login session
# On macOS standard Chrome User Data is located at:
CHROME_USER_DATA = os.path.expanduser("~/Library/Application Support/Google/Chrome")


async def upload_video(
    video_path: str, title: str, description: str, is_kids: bool = False, visibility: str = "PUBLIC"
):
    if not os.path.exists(video_path):
        print(f"Error: Video file not found: {video_path}")
        return

    print("Launching Chrome session...")
    async with async_playwright() as p:
        # Launch persistent context with existing profile or a dedicated automation profile
        # Note: If regular Chrome is open, create a cloned or dedicated profile directory to avoid lock conflicts
        profile_dir = Path("./chrome_yt_profile").resolve()
        profile_dir.mkdir(parents=True, exist_ok=True)

        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
            channel="chrome",  # Uses local Google Chrome
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"],
        )

        page = context.pages[0] if context.pages else await context.new_page()

        print("Navigating to YouTube Studio...")
        await page.goto("https://studio.youtube.com", wait_until="networkidle")

        # Check if user needs to log in
        if "accounts.google.com" in page.url:
            print("Please sign in into your YouTube / Google account in the browser window.")
            print("Waiting for login to complete and redirect back to Studio...")
            await page.wait_for_url("https://studio.youtube.com/**", timeout=300000)

        print("Opening Upload Dialog...")
        # Step 1: Open Create menu / direct upload dialog
        create_btn = page.locator("#create-icon, button[aria-label='Create'], ytcp-button#create-icon")
        if await create_btn.count() > 0:
            await create_btn.first.click()
            await page.wait_for_timeout(1000)

            upload_option = page.locator("tp-yt-paper-item:has-text('Upload videos')")
            if await upload_option.count() > 0:
                await upload_option.first.click()

        # Step 2: Set input files
        print(f"Selecting video file: {video_path}")
        file_input = page.locator("input[type='file']")
        await file_input.wait_for(state="attached", timeout=60000)
        await file_input.set_input_files(video_path)

        print("File uploaded. Waiting for details dialog...")
        await page.wait_for_selector("#textbox[aria-label*='title' i]", timeout=60000)
        await page.wait_for_timeout(3000)

        # Step 3: Enter Title
        print("Filling Title...")
        title_box = page.locator("#textbox[aria-label*='title' i]").first
        await title_box.click()
        await title_box.fill("")
        await title_box.type(title)

        # Step 4: Enter Description
        print("Filling Description...")
        desc_box = page.locator("#textbox[aria-label*='description' i]").first
        if await desc_box.count() > 0:
            await desc_box.click()
            await desc_box.fill("")
            await desc_box.type(description)

        # Step 5: Audience (Made for Kids)
        print(f"Setting audience (Made for kids: {is_kids})...")
        radio_name = "VIDEO_MADE_FOR_KIDS_MFK" if is_kids else "VIDEO_MADE_FOR_KIDS_NOT_MFK"
        kids_radio = page.locator(f"tp-yt-paper-radio-button[name='{radio_name}']")
        if await kids_radio.count() > 0:
            await kids_radio.click()

        # Step 6: Step through wizard (Next -> Next -> Next -> Visibility)
        print("Navigating wizard steps...")
        next_button = page.locator("#next-button")
        for step in range(3):
            await page.wait_for_timeout(2000)
            if await next_button.is_enabled():
                await next_button.click()
                print(f"Clicked Next ({step + 1}/3)")

        # Step 7: Set Visibility
        await page.wait_for_timeout(2000)
        print(f"Selecting visibility: {visibility}...")
        vis_radio = page.locator(f"tp-yt-paper-radio-button[name='{visibility}']")
        if await vis_radio.count() > 0:
            await vis_radio.click()

        print("Done setting metadata!")
        print("You can verify the settings in the open browser window and click 'Save' / 'Publish'.")

        # Keep browser open for user inspection
        await asyncio.sleep(60)
        await context.close()


if __name__ == "__main__":
    import sys

    target_video = sys.argv[1] if len(sys.argv) > 1 else VIDEO_FILE_PATH
    if not target_video:
        print("Usage: python upload_youtube.py <path_to_video.mp4>")
        print("Or set VIDEO_FILE_PATH directly in upload_youtube.py")
    else:
        asyncio.run(upload_video(target_video, TITLE, DESCRIPTION, IS_MADE_FOR_KIDS, VISIBILITY))
