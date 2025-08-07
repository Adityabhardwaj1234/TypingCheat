import pyautogui
import time
import threading
from tkinter import *
from playwright.sync_api import sync_playwright
from pynput import keyboard
import math

pyautogui.FAILSAFE = True
stop_flag = threading.Event()
typed_chars = 0
start_time = None

test_modes = {
    "English": "https://10fastfingers.com/typing-test/english",
    "Hindi": "https://10fastfingers.com/typing-test/hindi",
    "Russian": "https://10fastfingers.com/typing-test/russian",
    "German": "https://10fastfingers.com/typing-test/german",
    "Advanced (English)": "https://10fastfingers.com/advanced-typing-test/english",
    "Typing Race (English)": "https://10fastfingers.com/typing-test/english/1"
}

def get_typing_delay(wpm):
    chars_per_word = 5
    cps = (wpm * chars_per_word) / 60
    return 1.0 / cps

def listen_for_stop():
    def on_press(key):
        if key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
            stop_flag.set()
            return False
    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

def show_live_wpm_window():
    popup = Tk()
    popup.title("Live WPM")
    popup.geometry("200x80")
    popup.configure(bg="#1e1e2f")

    wpm_label = Label(popup, text="WPM: 0", font=("Segoe UI", 16, "bold"), bg="#1e1e2f", fg="cyan")
    wpm_label.pack(expand=True)

    def update_wpm_loop():
        global typed_chars, start_time
        while not stop_flag.is_set():
            if start_time:
                elapsed = time.time() - start_time
                wpm = ((typed_chars / 5) / (elapsed / 60)) if elapsed > 0 else 0
                wpm_label.config(text=f"WPM: {int(wpm)}")
            time.sleep(1)

    threading.Thread(target=update_wpm_loop, daemon=True).start()
    popup.mainloop()

def type_test_loop(url, wpm, auto_retry):
    delay = get_typing_delay(wpm)

    def run():
        global typed_chars, start_time
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=25)
            context = browser.new_context()
            page = context.new_page()

            while not stop_flag.is_set():
                typed_chars = 0
                start_time = time.time()

                print(f"\n🔁 Loading test: {url}")
                page.goto(url)

                try:
                    page.wait_for_selector("#row1", timeout=30000)
                    page.wait_for_selector("#inputfield", timeout=30000)
                except Exception as e:
                    print("❌ Error loading test:", e)
                    break

                words = page.eval_on_selector_all("span.word", "els => els.map(e => e.textContent)")
                print(f"📝 Typing {len(words)} words...")

                page.click("#inputfield", force=True)
                time.sleep(2)

                for word in words:
                    if stop_flag.is_set():
                        break
                    pyautogui.typewrite(word)
                    pyautogui.press('space')
                    typed_chars += len(word) + 1
                    time.sleep(delay)

                if not auto_retry or stop_flag.is_set():
                    break

                print("✅ Test done. Restarting in 5 seconds...")
                time.sleep(5)

            try:
                browser.close()
            except:
                pass

    threading.Thread(target=listen_for_stop, daemon=True).start()
    threading.Thread(target=show_live_wpm_window, daemon=True).start()
    threading.Thread(target=run).start()

def open_gui():
    root = Tk()
    root.title("🔥 10FastFingers Auto Typing Bot")
    root.geometry("500x400")

    is_dark = BooleanVar(value=True)
    auto_retry = BooleanVar(value=True)
    selected_mode = StringVar(root)
    selected_mode.set("English")

    wpm_var = StringVar(root)
    wpm_var.set("200")

    themes = {
        "dark": {"bg": "#1e1e2f", "fg": "white", "button": "#00adb5"},
        "light": {"bg": "#f4f4f4", "fg": "black", "button": "#007acc"},
    }

    def apply_theme():
        theme = themes["dark"] if is_dark.get() else themes["light"]
        root.configure(bg=theme["bg"])
        for widget in root.winfo_children():
            if isinstance(widget, Label):
                widget.config(bg=theme["bg"], fg=theme["fg"])
            elif isinstance(widget, Button):
                widget.config(bg=theme["button"], fg="white", activebackground=theme["fg"])
            elif isinstance(widget, OptionMenu):
                widget.config(bg=theme["bg"], fg=theme["fg"], highlightthickness=0)
            elif isinstance(widget, Checkbutton):
                widget.config(bg=theme["bg"], fg=theme["fg"], selectcolor=theme["bg"])

    Label(root, text="Select Typing Test Mode", font=("Segoe UI", 12, "bold")).pack(pady=(20, 5))
    OptionMenu(root, selected_mode, *test_modes.keys()).pack()

    Label(root, text="Select Typing Speed (WPM)", font=("Segoe UI", 12, "bold")).pack(pady=(20, 5))
    OptionMenu(root, wpm_var, *[str(w) for w in range(100, 451, 25)]).pack()

    Checkbutton(root, text="🔁 Auto-Retry Mode", variable=auto_retry).pack(pady=10)

    Button(root, text="Start Typing", font=("Segoe UI", 11, "bold"),
           command=lambda: launch_and_close(root, selected_mode, wpm_var, auto_retry)).pack(pady=10)

    Button(root, text="Toggle Theme 🌓", font=("Segoe UI", 9),
           command=lambda: [is_dark.set(not is_dark.get()), apply_theme()]).pack()

    Label(root, text="Press Ctrl key at any time to stop", font=("Segoe UI", 9)).pack(pady=10)

    apply_theme()
    root.mainloop()

def launch_and_close(window, selected_mode, wpm_var, auto_retry):
    url = test_modes[selected_mode.get()]
    wpm = int(wpm_var.get())
    window.destroy()
    type_test_loop(url, wpm, auto_retry.get())

if __name__ == "__main__":
    open_gui()