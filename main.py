import os
import re
import struct
import math
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk
import webbrowser
from pathlib import Path

try:
    import speech_recognition as sr
    import sounddevice as sd
except ImportError:
    sr = None
    sd = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

APP_ALIASES = {
    "chrome": ["chrome", "google chrome", "کروم", "گوگل کروم"],
    "edge": ["edge", "microsoft edge", "ایج"],
    "notepad": ["notepad", "نوٹ پیڈ"],
    "calculator": ["calculator", "calc", "کیلکولیٹر"],
    "paint": ["paint", "پینٹ"],
    "explorer": ["file explorer", "explorer", "فائل ایکسپلورر", "فائلیں"],
    "settings": ["settings", "windows settings", "سیٹنگز", "ترتیبات"],
    "control panel": ["control panel", "کنٹرول پینل"],
    "task manager": ["task manager", "ٹاسک مینیجر"],
    "word": ["word", "ms word", "مائیکروسافٹ ورڈ"],
    "excel": ["excel", "ایکسِل"],
    "vscode": ["vs code", "visual studio code", "وی ایس کوڈ"],
}
SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
}
BLOCKED_WORDS = [
    "delete", "remove", "erase", "uninstall", "format", "overwrite",
    "ڈیلیٹ", "حذف", "مٹا", "فارمیٹ", "ان انسٹال", "اوور رائٹ"
]


def clean_command(value):
    value = value.strip().lower()
    value = re.sub(r"[؟?!.،,]", " ", value)
    return " ".join(value.split())


class Oyy:
    def __init__(self, root):
        self.root = root
        self.root.title("Oyy")
        self.root.geometry("88x96+30+160")
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)
        self.root.resizable(False, False)
        self.root.configure(bg="#101827")
        self.running = True
        self.paused = False
        self.speaking = threading.Event()
        self.tts_lock = threading.Lock()
        self.status = tk.StringVar(value="تیار ہوں — مجھے 'اوئے' کہہ کر بلائیں")
        self.last_heard = tk.StringVar(value="میں آپ کی آواز سننے کے لیے تیار ہوں۔")
        self.voice = None
        if pyttsx3:
            try:
                self.voice = pyttsx3.init()
                self.voice.setProperty("rate", 155)
                # Prefer an installed Urdu voice if Windows provides one.
                for item in self.voice.getProperty("voices"):
                    label = (item.name + " " + item.id).lower()
                    if "urdu" in label or "pak" in label:
                        self.voice.setProperty("voice", item.id)
                        break
            except Exception:
                self.voice = None

        # Compact, borderless human-like desktop companion. No minimize button.
        self.face = tk.Canvas(root, width=84, height=92, bg="#101827",
                              highlightthickness=0, cursor="hand2")
        self.face.pack(fill="both", expand=True)
        self.draw_face(False)

        # Right-click provides pause/resume and exit without visible window controls.
        self.menu = tk.Menu(root, tearoff=0, bg="#203449", fg="white",
                            activebackground="#365b7b", activeforeground="white")
        self.menu.add_command(label="مائیک روکیں / چلائیں", command=self.toggle_pause)
        self.menu.add_separator()
        self.menu.add_command(label="Oyy بند کریں", command=self.close)

        for widget in (root, self.face):
            widget.bind("<ButtonPress-1>", self.drag_start)
            widget.bind("<B1-Motion>", self.drag_move)
            widget.bind("<Button-3>", self.show_menu)
            widget.bind("<Button-2>", self.show_menu)

        self.install_startup()
        self.respond("السلام علیکم! میں اوئے ہوں۔ مجھے 'اوئے' کہہ کر اپنی بات بتائیں۔", speak=True)
        if sr is None or sd is None:
            self.status.set("مائیک کے پیکجز دستیاب نہیں؛ run.bat دوبارہ چلائیں۔")
        else:
            threading.Thread(target=self.listen_loop, daemon=True).start()

    def draw_face(self, active):
        self.face.delete("all")
        # Simple friendly human avatar: hair, face, neck and shoulders.
        ring = "#72d6ff" if active else "#456783"
        self.face.create_oval(5, 3, 79, 77, fill="#172b40", outline=ring, width=3)
        self.face.create_oval(25, 13, 59, 51, fill="#e7b995", outline="")
        self.face.create_arc(23, 8, 61, 39, start=0, extent=180,
                             style="pieslice", fill="#273344", outline="#273344")
        self.face.create_oval(33, 31, 37, 35, fill="#17202a", outline="")
        self.face.create_oval(47, 31, 51, 35, fill="#17202a", outline="")
        self.face.create_arc(35, 35, 49, 46, start=205, extent=130,
                             style="arc", outline="#8b4d43", width=2)
        self.face.create_rectangle(38, 48, 46, 57, fill="#d8a783", outline="")
        self.face.create_arc(16, 48, 68, 91, start=0, extent=180,
                             style="pieslice", fill="#397da8", outline="#397da8")
        if active:
            self.face.create_oval(67, 66, 79, 78, fill="#55df9a", outline="#d7fff0", width=2)

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def drag_start(self, event):
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def drag_move(self, event):
        self.root.geometry(f"+{event.x_root-self._drag_x}+{event.y_root-self._drag_y}")

    def install_startup(self):
        # Create a Startup-folder launcher; no registry changes are made.
        try:
            startup = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"
            startup.mkdir(parents=True, exist_ok=True)
            launcher = Path(__file__).resolve()
            vbs = startup / "Oyy.vbs"
            escaped = str(launcher).replace('"', '""')
            script = (
                'Set sh = CreateObject("WScript.Shell")\n'
                f'sh.Run "py ""{escaped}""", 0, False\n'
            )
            if not vbs.exists() or vbs.read_text(encoding="utf-8", errors="ignore") != script:
                vbs.write_text(script, encoding="utf-8")
        except Exception:
            self.root.after(0, lambda: self.status.set("Startup خودکار سیٹ نہ ہو سکا؛ run.bat سے چلائیں۔"))

    def set_status(self, message, heard=None, active=False):
        if not self.running:
            return
        self.status.set(message)
        if heard is not None:
            self.last_heard.set(heard)
        self.draw_face(active)

    def respond(self, message, speak=True):
        self.root.after(0, lambda m=message: self.set_status(m, active=speak))
        if speak:
            self.say(message)

    def say(self, message):
        if not self.voice:
            return

        def worker():
            with self.tts_lock:
                self.speaking.set()
                try:
                    self.voice.say(message)
                    self.voice.runAndWait()
                except Exception:
                    pass
                finally:
                    self.speaking.clear()
                    if self.running:
                        self.root.after(0, lambda: self.set_status(
                            "سن رہا ہوں — 'اوئے' کہہ کر بلائیں۔" if not self.paused else "مائیک عارضی طور پر بند ہے۔"
                        ))
        threading.Thread(target=worker, daemon=True).start()

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.configure(text="آواز چلائیں" if self.paused else "آواز روکیں")
        self.set_status("مائیک عارضی طور پر بند ہے۔" if self.paused else "سن رہا ہوں — 'اوئے' کہہ کر بلائیں۔")

    def listen_loop(self):
        recognizer = sr.Recognizer()
        recognizer.dynamic_energy_threshold = True
        while self.running:
            if self.paused or self.speaking.is_set():
                time.sleep(0.2)
                continue
            try:
                rate = 16000
                chunks = []
                speech_started = False
                quiet_chunks = 0
                with sd.RawInputStream(samplerate=rate, blocksize=rate // 4,
                                       dtype="int16", channels=1) as stream:
                    while self.running and not self.paused and not self.speaking.is_set():
                        data, overflow = stream.read(rate // 4)
                        raw = bytes(data)
                        # RMS energy detects speech boundaries; no audio is saved to disk.
                        samples = struct.unpack("<" + "h" * (len(raw) // 2), raw)
                        level = math.sqrt(sum(sample * sample for sample in samples) / max(1, len(samples)))
                        if level > 450:
                            speech_started = True
                            quiet_chunks = 0
                            chunks.append(raw)
                            self.root.after(0, lambda: self.draw_face(True))
                        elif speech_started:
                            chunks.append(raw)
                            quiet_chunks += 1
                            if quiet_chunks >= 4:
                                break
                        if len(chunks) >= 48:
                            break
                if not chunks:
                    continue
                audio = sr.AudioData(b"".join(chunks), rate, 2)
                try:
                    heard = recognizer.recognize_google(audio, language="ur-PK")
                except sr.UnknownValueError:
                    continue
                except sr.RequestError:
                    self.root.after(0, lambda: self.set_status("انٹرنیٹ یا speech service دستیاب نہیں۔"))
                    time.sleep(2)
                    continue
                self.root.after(0, lambda h=heard: self.set_status("آپ نے کہا: " + h, h, True))
                self.handle_voice(heard)
            except Exception as error:
                msg = str(error)
                self.root.after(0, lambda m=msg: self.set_status("مائیک کی خرابی: " + m))
                time.sleep(2)

    def handle_voice(self, heard):
        text = clean_command(heard)
        wake_words = ["oyy", "اوئے", "اوے", "اوی"]
        found = next((word for word in wake_words if word in text), None)
        if not found:
            return
        command = text.replace(found, "", 1).strip()
        if not command:
            self.respond("جی، بتائیں کیا کرنا ہے؟")
            return
        self.process(command)

    def process(self, raw):
        text = clean_command(raw)
        if any(word in text for word in BLOCKED_WORDS):
            self.respond("معذرت، میری اجازت میں فائل ڈیلیٹ، ان انسٹال یا فارمیٹ کرنا شامل نہیں۔")
            return
        if any(word in text for word in ["help", "مدد", "کیا کر سکتے"]):
            self.respond("آپ کسی ایپ، فائل، فولڈر یا ویب سائٹ کا نام لے کر کہہ سکتے ہیں کہ اسے کھولو۔")
            return
        for site, url in SITES.items():
            if site in text or (site == "youtube" and "یوٹیوب" in text) or (site == "google" and "گوگل" in text):
                webbrowser.open(url)
                self.respond(f"جی، {site} کھول رہا ہوں۔")
                return
        target = text
        for phrase in ["open ", " kholo", " کھولو", " کھول دو", " کھولیں", " کھول"]:
            target = target.replace(phrase, " ").strip()
        for app, aliases in APP_ALIASES.items():
            if any(alias in target for alias in aliases):
                try:
                    commands = {
                        "chrome": ["cmd", "/c", "start", "", "chrome"],
                        "edge": ["cmd", "/c", "start", "", "msedge"],
                        "notepad": ["notepad.exe"],
                        "calculator": ["calc.exe"],
                        "paint": ["mspaint.exe"],
                        "explorer": ["explorer.exe"],
                        "settings": ["cmd", "/c", "start", "", "ms-settings:"],
                        "control panel": ["control.exe"],
                        "task manager": ["taskmgr.exe"],
                        "word": ["cmd", "/c", "start", "", "winword"],
                        "excel": ["cmd", "/c", "start", "", "excel"],
                        "vscode": ["cmd", "/c", "start", "", "code"],
                    }
                    subprocess.Popen(commands[app])
                    self.respond("جی، " + app + " کھول رہا ہوں۔")
                except Exception:
                    self.respond("یہ ایپ نہیں کھل سکی۔ ممکن ہے یہ انسٹال نہ ہو۔")
                return
        # Open a user-specified existing file or folder path without shell execution.
        path = os.path.expandvars(os.path.expanduser(target.strip().strip('"')))
        if path and os.path.exists(path):
            try:
                os.startfile(path)
                self.respond("جی، آپ کی فائل یا فولڈر کھول رہا ہوں۔")
            except Exception:
                self.respond("یہ فائل یا فولڈر نہیں کھل سکا۔")
            return
        # Ask Windows to find a matching installed app from its Start Apps catalogue.
        if target:
            try:
                ps = (
                    "$n=$env:OYY_APP_QUERY; "
                    "$a=Get-StartApps | Where-Object { $_.Name -like ('*'+$n+'*') } | Select-Object -First 1; "
                    "if ($a) { Start-Process ('shell:AppsFolder\\'+$a.AppID); exit 0 } else { exit 2 }"
                )
                env = os.environ.copy()
                env["OYY_APP_QUERY"] = target
                result = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                                        env=env, capture_output=True, timeout=12)
                if result.returncode == 0:
                    self.respond("جی، ونڈوز میں ملنے والی ایپ کھول رہا ہوں۔")
                    return
            except Exception:
                pass
        self.respond("مجھے یہ ایپ یا راستہ نہیں ملا۔ اس کا درست نام یا مکمل فائل پاتھ بتائیں۔")

    def close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = Oyy(window)
    window.protocol("WM_DELETE_WINDOW", app.close)
    window.mainloop()
