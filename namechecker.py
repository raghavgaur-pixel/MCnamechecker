import requests
import itertools
import string
import time
import threading
import os
import tkinter as tk
from tkinter import ttk, messagebox
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

API_URL = "https://api.mojang.com/users/profiles/minecraft/{}"
RESULT_FOLDER = "results"
TIMEOUT = 10

os.makedirs(RESULT_FOLDER, exist_ok=True)


# ================= ENGINE =================

class NameChecker:
    def __init__(self, delay, progress_callback, log_callback):
        self.delay = delay
        self.running = True
        self.progress_callback = progress_callback
        self.log_callback = log_callback
        self.session = self._create_session()

    def _create_session(self):
        session = requests.Session()
        retry = Retry(
            total=5,
            backoff_factor=1.5,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        return session

    def check_name(self, name):
        try:
            resp = self.session.get(API_URL.format(name), timeout=TIMEOUT)
            if resp.status_code == 200:
                return "taken"
            if resp.status_code in (204, 404) or not resp.text.strip():
                return "available"
            return "error"
        except:
            return "error"

    def generate_names(self, length, charset, must_include, underscore_end):
        for combo in itertools.product(charset, repeat=length):
            if must_include and not any(c in combo for c in must_include):
                continue
            name = "".join(combo)
            if underscore_end:
                name += "_"
            yield name

    def calculate_total(self, length, charset, must_include):
        total = len(charset) ** length
        if must_include:
            total = int(total * 0.6)
        return total

    def start(self, length, charset, must_include, underscore_end):
        available_file = os.path.join(RESULT_FOLDER, "available.txt")
        taken_file = os.path.join(RESULT_FOLDER, "taken.txt")

        total = self.calculate_total(length, charset, must_include)
        checked = 0
        start_time = time.time()

        self.log_callback("Started checking...\n")

        for name in self.generate_names(length, charset, must_include, underscore_end):
            if not self.running:
                self.log_callback("Stopped by user.\n")
                break

            status = self.check_name(name)

            if status == "available":
                with open(available_file, "a") as f:
                    f.write(name + "\n")
                self.log_callback(f"[AVAILABLE] {name}\n")

            elif status == "taken":
                with open(taken_file, "a") as f:
                    f.write(name + "\n")

            else:
                self.log_callback(f"[ERROR] {name}\n")

            checked += 1

            elapsed = time.time() - start_time
            speed = checked / elapsed if elapsed > 0 else 0
            remaining = (total - checked) / speed if speed > 0 else 0

            self.progress_callback(checked, total, remaining, speed)
            time.sleep(self.delay)

        self.log_callback("Finished.\n")

    def stop(self):
        self.running = False


# ================= GUI =================

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Minecraft Name Checker")
        self.root.geometry("760x600")
        self.root.configure(bg="#1e1e1e")

        self.style = ttk.Style()
        self.setup_theme()

        self.checker = None
        self.thread = None

        self.build_ui()

    def setup_theme(self):
        self.style.theme_use("clam")

        bg = "#1e1e1e"
        field = "#2b2b2b"
        fg = "white"

        self.style.configure(".", background=bg, foreground=fg)
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabel", background=bg, foreground=fg)
        self.style.configure("TLabelframe", background=bg, foreground=fg)
        self.style.configure("TLabelframe.Label", background=bg, foreground=fg)

        self.style.configure("TEntry",
                             fieldbackground=field,
                             foreground=fg)

        self.style.configure("TCombobox",
                             fieldbackground=field,
                             background=field,
                             foreground=fg)

        self.style.map("TCombobox",
                       fieldbackground=[("readonly", field)],
                       foreground=[("readonly", fg)])

        self.style.configure("Accent.TButton",
                             background="#4CAF50",
                             foreground="white")

        self.style.configure("Horizontal.TProgressbar",
                             troughcolor=field,
                             background="#4CAF50")

    def build_ui(self):
        main = ttk.Frame(self.root, padding=20)
        main.pack(fill="both", expand=True)

        # ===== CONFIG =====
        config_frame = ttk.LabelFrame(main, text=" Configuration ")
        config_frame.pack(fill="x", pady=10)

        ttk.Label(config_frame, text="Length:").grid(row=0, column=0, padx=5, pady=5)
        self.length_entry = ttk.Entry(config_frame, width=10)
        self.length_entry.insert(0, "3")
        self.length_entry.grid(row=0, column=1)

        ttk.Label(config_frame, text="Must Include:").grid(row=0, column=2)
        self.include_entry = ttk.Entry(config_frame, width=15)
        self.include_entry.grid(row=0, column=3)

        ttk.Label(config_frame, text="Delay (sec):").grid(row=0, column=4)
        self.delay_entry = ttk.Entry(config_frame, width=10)
        self.delay_entry.insert(0, "1")
        self.delay_entry.grid(row=0, column=5)

        self.underscore_var = tk.BooleanVar()
        ttk.Checkbutton(config_frame, text="Add '_' at end",
                        variable=self.underscore_var)\
            .grid(row=1, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Label(config_frame, text="Charset:").grid(row=1, column=2)
        self.charset_combo = ttk.Combobox(config_frame, width=25, values=[
            "Lowercase letters",
            "Lowercase + numbers",
            "Letters + numbers + underscore"
        ])
        self.charset_combo.current(1)
        self.charset_combo.grid(row=1, column=3, columnspan=2)

        # ===== CONTROLS =====
        control_frame = ttk.Frame(main)
        control_frame.pack(fill="x", pady=10)

        self.start_btn = ttk.Button(control_frame,
                                    text="Start",
                                    style="Accent.TButton",
                                    command=self.start)
        self.start_btn.pack(side="left", padx=5)

        self.stop_btn = ttk.Button(control_frame,
                                   text="Stop",
                                   command=self.stop,
                                   state="disabled")
        self.stop_btn.pack(side="left")

        # ===== PROGRESS =====
        progress_frame = ttk.LabelFrame(main, text=" Progress ")
        progress_frame.pack(fill="x", pady=10)

        self.progress = ttk.Progressbar(progress_frame, length=650)
        self.progress.pack(pady=5)

        self.stats_label = ttk.Label(progress_frame,
                                     text="Checked: 0 | Speed: 0/s | ETA: --")
        self.stats_label.pack()

        # ===== LOG =====
        log_frame = ttk.LabelFrame(main, text=" Log ")
        log_frame.pack(fill="both", expand=True, pady=10)

        self.log_box = tk.Text(log_frame,
                               bg="#1a1a1a",
                               fg="#00ff88",
                               insertbackground="white",
                               relief="flat")
        self.log_box.pack(fill="both", expand=True)

    def get_charset(self):
        choice = self.charset_combo.get()
        if choice == "Lowercase letters":
            return string.ascii_lowercase
        if choice == "Lowercase + numbers":
            return string.ascii_lowercase + string.digits
        return string.ascii_lowercase + string.digits + "_"

    def format_time(self, seconds):
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hrs:02}:{mins:02}:{secs:02}"

    def update_progress(self, checked, total, remaining, speed):
        def gui_update():
            percent = (checked / total) * 100 if total else 0
            self.progress["value"] = percent
            eta = self.format_time(remaining)
            self.stats_label.config(
                text=f"Checked: {checked}/{total} | "
                     f"Speed: {speed:.2f}/s | ETA: {eta}"
            )
        self.root.after(0, gui_update)

    def log(self, message):
        def gui_log():
            self.log_box.insert(tk.END, message)
            self.log_box.see(tk.END)

            # auto trim
            if int(self.log_box.index("end-1c").split('.')[0]) > 500:
                self.log_box.delete("1.0", "50.0")

        self.root.after(0, gui_log)

    def start(self):
        try:
            length = int(self.length_entry.get())
            delay = float(self.delay_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric input")
            return

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        charset = self.get_charset()
        must_include = self.include_entry.get()
        underscore_end = self.underscore_var.get()

        self.checker = NameChecker(delay,
                                   self.update_progress,
                                   self.log)

        self.thread = threading.Thread(
            target=self.checker.start,
            args=(length, charset, must_include, underscore_end),
            daemon=True
        )
        self.thread.start()

    def stop(self):
        if self.checker:
            self.checker.stop()

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
