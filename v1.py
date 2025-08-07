import pyautogui
import time
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

pyautogui.FAILSAFE = True  # Move mouse to top-left corner to instantly stop

def get_typing_delay():
    try:
        wps = float(input("Enter typing speed (words per second): "))
        return 1.0 / wps
    except ValueError:
        print("Invalid input. Try again.")
        return get_typing_delay()


def main():
    typing_delay = get_typing_delay()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=50)
        context = browser.new_context()
        page = context.new_page()

        print("🔗 Opening website...")
        page.goto("https://10fastfingers.com/typing-test/english", timeout=60000)

        try:
            print("⏳ Waiting for word box and input box...")
            page.wait_for_selector("#row1", timeout=30000)
            page.wait_for_selector("#inputfield", timeout=30000)
        except PlaywrightTimeoutError:
            print("❌ Timeout while loading page elements.")
            browser.close()
            return

        # Get all words from the visible word row
        word_container = page.query_selector("#row1")
        if not word_container:
            print("❌ Could not find the word container.")
            browser.close()
            return

        words = word_container.inner_text().strip().split()
        print(f"✅ Found {len(words)} words.")

        print("⌛ Typing will begin in 3 seconds. Move your mouse over the browser...")
        time.sleep(3)

        try:
            # Click the input box and focus it
            page.click("#inputfield", force=True)
            time.sleep(0.5)

            for word in words:
                pyautogui.typewrite(word)
                pyautogui.press('space')
                time.sleep(typing_delay)

        except KeyboardInterrupt:
            print("\n🛑 Typing stopped by user (Ctrl+C).")

        finally:
            print("✅ Done. Closing browser.")
            browser.close()


if __name__ == "__main__":
    main()
