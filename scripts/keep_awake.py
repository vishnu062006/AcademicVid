"""
Keep the Streamlit Community Cloud app awake.

Streamlit Cloud puts an app to sleep after a period with no visitors (about 12 hours at
the time of writing). A plain HTTP ping does not count: the sleeping page answers 200 OK
and only wakes the app when someone clicks "Yes, get this app back up!". So this script
opens the app in a real (headless) browser, clicks that button if it is there, and waits
for the app to load. It is run by .github/workflows/keep-awake.yml every few hours.

Run it yourself:   pip install playwright && playwright install chromium
                   APP_URL=https://<your-app>.streamlit.app python scripts/keep_awake.py
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

WAKE_TEXT = "get this app back up"     # part of the button label on the sleep page
ERROR_TEXT = "Error running app"        # Streamlit Cloud's "Oh no." page: the app crashed
APP_TEXT = "Arivu"                      # shown by our own app once it has loaded (branding.APP_NAME)
LOAD_TIMEOUT_MS = 60_000
WAKE_WAIT_SECONDS = 180                 # waking can take a couple of minutes ("in the oven")
BOOT_WAIT_SECONDS = 240                 # after waking, how long the app may take to start


def _page_text(page) -> str:
    """Visible text of the page and of every frame (the app runs inside an iframe)."""
    parts = []
    for frame in page.frames:
        try:
            parts.append(frame.inner_text("body", timeout=5_000))
        except Exception:
            pass
    return "\n".join(parts)


def _wait_for_app(page, seconds: int) -> int:
    """0 when our app has really loaded, 1 when Streamlit shows its error page or the app
    never appears. A crashed app must fail the job, so GitHub sends an email."""
    deadline = time.time() + seconds
    while time.time() < deadline:
        text = _page_text(page)
        if ERROR_TEXT in text:
            print("FAILED: Streamlit shows 'Error running app' - the app crashed while starting. "
                  "Open share.streamlit.io -> the app -> Manage app to read its logs, then Reboot.")
            return 1
        if APP_TEXT in text and WAKE_TEXT not in text:
            print("App is up and showing its page.")
            return 0
        page.wait_for_timeout(10_000)
    print("FAILED: the app did not show its page within %ds." % seconds)
    return 1


def main() -> int:
    url = (os.environ.get("APP_URL") or "").strip()
    if not url.startswith("https://"):
        print("APP_URL is not set. Add it under GitHub repo Settings -> Secrets and variables "
              "-> Actions -> Variables, e.g. https://<your-app>.streamlit.app")
        return 1

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=LOAD_TIMEOUT_MS)
        page.wait_for_timeout(8_000)    # let the sleep page or the app render

        wake = page.get_by_role("button", name=WAKE_TEXT)
        if wake.count() > 0:
            print("App was asleep. Clicking the wake-up button...")
            wake.first.click()
            deadline = time.time() + WAKE_WAIT_SECONDS
            while page.get_by_role("button", name=WAKE_TEXT).count() > 0:
                if time.time() > deadline:
                    print("FAILED: still showing the sleep page after %ds." % WAKE_WAIT_SECONDS)
                    browser.close()
                    return 1
                page.wait_for_timeout(10_000)
            print("Wake-up started; waiting for the app to start...")

        result = _wait_for_app(page, BOOT_WAIT_SECONDS)
        browser.close()
        return result


if __name__ == "__main__":
    sys.exit(main())
