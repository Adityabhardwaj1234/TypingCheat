import pyautogui
import time
import threading
from tkinter import Tk, StringVar, OptionMenu, Button, Label, Frame, LEFT, RIGHT, BOTH
from playwright.sync_api import sync_playwright
from pynput import keyboard

pyautogui.FAILSAFE = True
stop_flag = threading.Event()

test_modes = {
    "English": "https://10fastfingers.com/typing-test/english",
    "Hindi": "https://10fastfingers.com/typing-test/hindi",
    "Russian": "https://10fastfingers.com/typing-test/russian",
    "German": "https://10fastfingers.com/typing-test/german",
    "Advanced (English)": "https://10fastfingers.com/advanced-typing-test/english"
}


def get_typing_delay(wpm):
    chars_per_word = 5
    cps = (wpm * chars_per_word) / 60
    return 1.0 / cps


def listen_for_stop():
    def on_press(key):
        try:
            if key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
                stop_flag.set()
                return False
        except:
            pass

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()


def type_test_loop(url, wpm):
    delay = get_typing_delay(wpm)

    def run():
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            while not stop_flag.is_set():
                print(f"🔁 Loading test: {url}")
                page.goto(url)

                try:
                    page.wait_for_selector("#row1", timeout=30000)
                    page.wait_for_selector("#inputfield", timeout=30000)
                except Exception as e:
                    print("❌ Error loading test:", e)
                    break

                words = page.query_selector("#row1").inner_text().strip().split()
                print(f"📝 Typing {len(words)} words...")

                page.click("#inputfield", force=True)
                time.sleep(3)

                for word in words:
                    if stop_flag.is_set():
                        break
                    pyautogui.typewrite(word)
                    pyautogui.press('space')
                    time.sleep(delay)

                if stop_flag.is_set():
                    break

                print("✅ Test done. Restarting in 5 seconds...")
                time.sleep(5)

            print("🛑 Typing loop ended.")
            browser.close()

    threading.Thread(target=listen_for_stop, daemon=True).start()
    threading.Thread(target=run).start()


# 💠 Styled GUI
def open_gui():
    root = Tk()
    root.title("🔥 10FastFingers Auto Typing Bot")
    root.geometry("450x300")
    root.configure(bg="#1e1e2f")

    selected_mode = StringVar(root)
    selected_mode.set("English")

    wpm_var = StringVar(root)
    wpm_var.set("150")

    # Fonts and colors
    font_label = ("Segoe UI", 12, "bold")
    font_button = ("Segoe UI", 11, "bold")

    Label(root, text="Select Typing Test Mode", font=font_label, fg="white", bg="#1e1e2f").pack(pady=(20, 10))
    OptionMenu(root, selected_mode, *test_modes.keys()).pack(pady=5)

    Label(root, text="Select Typing Speed (WPM)", font=font_label, fg="white", bg="#1e1e2f").pack(pady=(20, 10))
    OptionMenu(root, wpm_var, *[str(w) for w in range(100, 401, 25)]).pack(pady=5)

    def launch():
        mode = selected_mode.get()
        wpm = int(wpm_var.get())
        url = test_modes[mode]
        root.destroy()
        type_test_loop(url, wpm)

    Button(root, text="Start Typing", command=launch, font=font_button,
           bg="#00adb5", fg="white", padx=10, pady=6, relief="flat").pack(pady=25)

    Label(root, text="Press Ctrl to stop typing at any time", fg="gray", bg="#1e1e2f", font=("Segoe UI", 9)).pack()

    root.mainloop()


if __name__ == "__main__":
    open_gui()
