import pyautogui
import time
import threading
from tkinter import Tk, StringVar, OptionMenu, Button, Label
from playwright.sync_api import sync_playwright
from pynput import keyboard

pyautogui.FAILSAFE = True

# Global stop flag
stop_flag = threading.Event()

# Supported modes
test_modes = {
    "English": "https://10fastfingers.com/typing-test/english",
    "Hindi": "https://10fastfingers.com/typing-test/hindi",
    "Russian": "https://10fastfingers.com/typing-test/russian",
    "German": "https://10fastfingers.com/typing-test/german",
    "Advanced (English)": "https://10fastfingers.com/advanced-typing-test/english"
}


def get_typing_delay(wpm):
    chars_per_word = 5  # Avg
    cps = (wpm * chars_per_word) / 60  # characters per second
    return 1.0 / cps


def listen_for_stop():
    # Stop typing if Ctrl+C is pressed anywhere
    def on_press(key):
        try:
            if key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
                stop_flag.set()
                return False  # Stop listener
        except:
            pass

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()


def start_typing(url, wpm):
    delay = get_typing_delay(wpm)

    def run():
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=25)
            context = browser.new_context()
            page = context.new_page()
            print(f"🔗 Opening {url}")
            page.goto(url)

            try:
                page.wait_for_selector("#row1", timeout=30000)
                page.wait_for_selector("#inputfield", timeout=30000)
            except Exception as e:
                print("❌ Error loading site:", e)
                browser.close()
                return

            words = page.query_selector("#row1").inner_text().strip().split()
            print(f"✅ Found {len(words)} words. Typing will begin in 3 seconds...")

            page.click("#inputfield", force=True)
            time.sleep(3)

            for word in words:
                if stop_flag.is_set():
                    print("🛑 Typing stopped.")
                    break
                pyautogui.typewrite(word)
                pyautogui.press('space')
                time.sleep(delay)

            browser.close()
            print("✅ Finished.")

    # Run both keyboard listener and playwright bot
    threading.Thread(target=listen_for_stop, daemon=True).start()
    threading.Thread(target=run).start()


# GUI
def open_gui():
    root = Tk()
    root.title("10FastFingers Typing Bot")

    selected_mode = StringVar(root)
    selected_mode.set("English")

    wpm_var = StringVar(root)
    wpm_var.set("150")  # Default fast WPM

    Label(root, text="Select Test Mode:").pack()
    OptionMenu(root, selected_mode, *test_modes.keys()).pack()

    Label(root, text="Typing Speed (WPM):").pack()
    OptionMenu(root, wpm_var, *[str(w) for w in range(100, 401, 25)]).pack()

    def launch():
        mode = selected_mode.get()
        wpm = int(wpm_var.get())
        url = test_modes[mode]
        root.destroy()
        start_typing(url, wpm)

    Button(root, text="Start Typing", command=launch).pack(pady=10)
    root.mainloop()


if __name__ == "__main__":
    open_gui()
