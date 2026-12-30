import os
import re
import struct
import math
import subprocess
import threading
import time
import tkinter as tk
import webbrowser
import json
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import quote_plus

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

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"
SYSTEM_PROMPT = (
    "You are Oyy, a helpful and professional desktop voice assistant. "
    "Always answer in the same writing style as the user's latest message: "
    "if the user writes Roman Urdu, reply in Pakistani Roman Urdu; "
    "if the user writes Urdu script, reply in Urdu script; "
    "if the user writes English, reply in English. Never use Hindi vocabulary or Devanagari. "
    "Keep spoken replies concise and conversational. "
    "You can answer general questions, explain things, and have friendly conversation. "
    "Do not claim you performed computer actions unless the app confirms them. "
    "You cannot delete files, uninstall apps, format drives, overwrite existing files, "
    "run terminal commands, or bypass security. If asked for those actions, politely refuse."
)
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
    "یوٹیوب": "https://www.youtube.com",
    "google": "https://www.google.com",
    "گوگل": "https://www.google.com",
    "gmail": "https://mail.google.com",
}
BLOCKED_WORDS = [
    "delete", "remove", "erase", "uninstall", "format", "overwrite", "wipe",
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
        self.root.geometry(f"46x50+{max(8, self.root.winfo_screenwidth()-58)}+{max(8, self.root.winfo_screenheight()-72)}")
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)
        self.root.resizable(False, False)
        self.root.configure(bg="#101827")
        self.running = True
        self.paused = False
        self.speaking = threading.Event()
        self.tts_lock = threading.Lock()
        self.ai_lock = threading.Lock()
        self.history = []
        self.awaiting_command_until = 0
        self.expanded = False
        self.status = tk.StringVar(value="Oyy ready")

        self.voice = None

        if pyttsx3:
            try:
                self.voice = pyttsx3.init()
                self.voice.setProperty("rate", 155)
                for item in self.voice.getProperty("voices"):
                    label = (item.name + " " + item.id).lower()
                    if "urdu" in label or "pak" in label:
                        self.voice.setProperty("voice", item.id)
                        break
            except Exception:
                self.voice = None

        self.face = tk.Canvas(root, width=46, height=50, bg="#101827",
                              highlightthickness=0, cursor="hand2")
        self.face.pack(fill="both", expand=True)
        self.draw_face("ready")

        self.menu = tk.Menu(root, tearoff=0, bg="#203449", fg="white",
                            activebackground="#365b7b", activeforeground="white")
        self.menu.add_command(label="مائیک روکیں / چلائیں", command=self.toggle_pause)
        self.menu.add_command(label="Oyy کی حالت", command=self.show_status)
        self.menu.add_separator()
        self.menu.add_command(label="Oyy بند کریں", command=self.close)

        for widget in (root, self.face):
            widget.bind("<ButtonPress-1>", self.drag_start)
            widget.bind("<B1-Motion>", self.drag_move)
            widget.bind("<Button-3>", self.show_menu)
            widget.bind("<Button-2>", self.show_menu)

        self.install_startup()
        self.respond("السلام علیکم! میں اوئے ہوں۔ اب آپ مجھ سے براہِ راست بات کر سکتے ہیں۔", speak=True)
        if sr is None or sd is None:
            self.set_status("مائیک کے پیکجز دستیاب نہیں؛ setup دوبارہ چلائیں۔")
        else:
            threading.Thread(target=self.listen_loop, daemon=True).start()

    def draw_face(self, state):
        self.face.delete("all")
        ring = {"ready": "#52728f", "listening": "#55df9a",
                "thinking": "#f2c66d", "speaking": "#72d6ff"}.get(state, "#52728f")
        if state == "ready":
            self.face.create_oval(2, 2, 44, 44, fill="#172b40", outline="#52728f", width=2)
            self.face.create_oval(13, 11, 33, 32, fill="#e9b995", outline="#c58e70")
            self.face.create_arc(12, 7, 34, 24, start=0, extent=180, style="pieslice", fill="#263344", outline="#263344")
            self.face.create_oval(18, 21, 20, 23, fill="#18212b", outline="")
            self.face.create_oval(26, 21, 28, 23, fill="#18212b", outline="")
            self.face.create_arc(19, 23, 28, 29, start=205, extent=130, style="arc", outline="#92584a", width=1)
            return
        self.face.create_oval(5, 3, 107, 105, fill="#101b2b", outline="#263c53", width=2)
        self.face.create_oval(10, 8, 102, 100, fill="#172b40", outline=ring, width=3)
        self.face.create_oval(36, 22, 76, 68, fill="#e9b995", outline="#c58e70", width=1)
        self.face.create_oval(33, 13, 79, 42, fill="#263344", outline="#263344")
        self.face.create_arc(34, 14, 78, 48, start=0, extent=180, style="pieslice", fill="#263344", outline="#263344")
        self.face.create_oval(47, 44, 51, 48, fill="#18212b", outline="")
        self.face.create_oval(62, 44, 66, 48, fill="#18212b", outline="")
        self.face.create_arc(49, 49, 64, 61, start=205, extent=130, style="arc", outline="#92584a", width=2)
        self.face.create_arc(23, 64, 89, 119, start=0, extent=180, style="pieslice", fill="#4388b5", outline="#4388b5")
        self.face.create_text(56, 116, text="OYY", fill="#eaf5ff", font=("Segoe UI", 8, "bold"))
        # Waving robot hand while active
        self.face.create_line(82, 78, 96, 65, fill="#e9b995", width=5, capstyle="round")
        self.face.create_line(95, 65, 100, 54, fill="#e9b995", width=4, capstyle="round")
        self.face.create_oval(86, 79, 99, 92, fill=ring, outline="#f1f7ff", width=2)

    def set_avatar_size(self, expanded):
        if self.expanded == expanded:
            return
        self.expanded = expanded
        width, height = (112, 124) if expanded else (46, 50)
        x = max(8, self.root.winfo_screenwidth() - width - 8)
        y = max(8, self.root.winfo_screenheight() - height - 42)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.face.configure(width=width, height=height)


    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def show_status(self):
        state = "مائیک بند ہے" if self.paused else "مائیک فعال ہے"
        message = state + "\nAI model: " + OLLAMA_MODEL
        self.respond(message, speak=True)

    def drag_start(self, event):
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def drag_move(self, event):
        self.root.geometry(f"+{event.x_root-self._drag_x}+{event.y_root-self._drag_y}")

    def install_startup(self):
        try:
            startup = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"
            startup.mkdir(parents=True, exist_ok=True)
            launcher = Path(__file__).resolve()
            vbs = startup / "Oyy.vbs"
            escaped = str(launcher).replace('"', '""')
            script = ('Set sh = CreateObject("WScript.Shell")\n'
                      f'sh.Run "py ""{escaped}""", 0, False\n')
            if not vbs.exists() or vbs.read_text(encoding="utf-8", errors="ignore") != script:
                vbs.write_text(script, encoding="utf-8")
        except Exception:
            self.root.after(0, lambda: self.set_status("Startup خودکار سیٹ نہ ہو سکا۔"))

    def set_status(self, message, active="ready"):
        if not self.running:
            return
        self.status.set(message)
        self.set_avatar_size(active != "ready")
        self.draw_face(active)

    def respond(self, message, speak=True):
        self.root.after(0, lambda m=message: self.set_status(m, "speaking" if speak else "ready"))
        if speak:
            self.say(message)

    def say(self, message):
        if not self.voice:
            self.root.after(0, lambda: self.set_status("آواز کے لیے Windows voice دستیاب نہیں۔", "ready"))
            return
        def worker():
            with self.tts_lock:
                self.speaking.set()
                self.root.after(0, lambda: self.draw_face("speaking"))
                try:
                    self.voice.say(message)
                    self.voice.runAndWait()
                except Exception:
                    pass
                finally:
                    self.speaking.clear()
                    if self.running:
                        self.root.after(0, lambda: self.set_status(
                            "مائیک عارضی طور پر بند ہے۔" if self.paused else "Oyy ready",
                            "ready"))
        threading.Thread(target=worker, daemon=True).start()

    def toggle_pause(self):
        self.paused = not self.paused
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
                        samples = struct.unpack("<" + "h" * (len(raw) // 2), raw)
                        level = math.sqrt(sum(sample * sample for sample in samples) / max(1, len(samples)))
                        if level > 450:
                            speech_started = True
                            quiet_chunks = 0
                            chunks.append(raw)
                            self.root.after(0, lambda: self.set_status("سن رہا ہوں…", "listening"))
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
                    self.root.after(0, lambda: self.set_status("آواز سمجھنے کے لیے انٹرنیٹ درکار ہے۔"))
                    time.sleep(2)
                    continue
                self.root.after(0, lambda h=heard: self.set_status("سنا: " + h[:42], "thinking"))
                self.handle_voice(heard)
            except Exception as error:
                msg = str(error)
                self.root.after(0, lambda m=msg: self.set_status("مائیک کی خرابی: " + m))
                time.sleep(2)

    def handle_voice(self, heard):
        # Conversation mode: every complete spoken turn is handled.
        # No wake word and no ten-second follow-up timer are required.
        text = clean_command(heard)
        if not text:
            return
        self.process(text)


    def find_start_menu_app(self, spoken_name):
        """Open a matching installed Start Menu shortcut without running shell commands."""
        roots = [
            Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
            Path(os.environ.get("PROGRAMDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
        ]
        wanted = clean_command(spoken_name)
        if not wanted:
            return False
        for root in roots:
            if not root.exists():
                continue
            try:
                for shortcut in root.rglob("*.lnk"):
                    label = clean_command(shortcut.stem)
                    if wanted == label or wanted in label or label in wanted:
                        os.startfile(str(shortcut))
                        return True
            except (OSError, PermissionError):
                continue
        return False

    def launch_app(self, app):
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

    def process(self, raw):
        text = clean_command(raw)
        if any(word in text for word in BLOCKED_WORDS):
            self.respond("معذرت، فائل ڈیلیٹ، ان انسٹال یا فارمیٹ کرنا میری اجازت میں شامل نہیں۔")
            return
        if any(word in text for word in ["help", "مدد", "کیا کر سکتے"]):
            self.respond("میں گفتگو کر سکتا ہوں، ایپس اور ویب سائٹس کھول سکتا ہوں، اور موجودہ فائل یا فولڈر پاتھ کھول سکتا ہوں۔")
            return

        # Search requests are safely opened as a Google results page.
        search_markers = ["search for ", "google ", "پر سرچ کرو ", "تلاش کرو "]
        for marker in search_markers:
            if marker in text:
                query = text.split(marker, 1)[1].strip()
                if query:
                    webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
                    self.respond("جی، گوگل پر تلاش کر رہا ہوں۔")
                    return

        for site, url in SITES.items():
            if site in text:
                webbrowser.open(url)
                self.respond("جی، ویب سائٹ کھول رہا ہوں۔")
                return

        target = text
        for phrase in ["open ", " kholo", " کھولو", " کھول دو", " کھولیں", " کھول"]:
            target = target.replace(phrase, " ").strip()
        for app, aliases in APP_ALIASES.items():
            if any(alias in target for alias in aliases):
                try:
                    self.launch_app(app)
                    self.respond("جی، " + app + " کھول رہا ہوں۔")
                except Exception:
                    self.respond("یہ ایپ نہیں کھل سکی۔ ممکن ہے انسٹال نہ ہو۔")
                return

        path = os.path.expandvars(os.path.expanduser(target.strip().strip('"')))
        if path and os.path.exists(path):
            try:
                os.startfile(path)
                self.respond("جی، آپ کی فائل یا فولڈر کھول رہا ہوں۔")
            except Exception:
                self.respond("یہ فائل یا فولڈر نہیں کھل سکا۔")
            return

        # Match other installed applications by their Start Menu shortcut names.
        open_prefixes = ["open ", "launch ", "start ", "کھولو ", "کھول دو ", "چلاؤ "]
        app_name = text
        for prefix in open_prefixes:
            if app_name.startswith(prefix):
                app_name = app_name[len(prefix):].strip()
                break
        if app_name and self.find_start_menu_app(app_name):
            self.respond("جی، " + app_name + " کھول رہا ہوں۔")
            return

        # Use local Ollama for open-ended conversation; it never receives OS tool access.
        self.ask_local_ai(raw)

    def ask_local_ai(self, prompt):
        def worker():
            self.root.after(0, lambda: self.set_status("Ollama se jawab le raha hoon…", "thinking"))
            try:
                with self.ai_lock:
                    self.history.append({"role": "user", "content": prompt})
                    self.history = self.history[-8:]
                    payload = {
                        "model": OLLAMA_MODEL,
                        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.history,
                        "stream": False,
                        "keep_alive": "5m",
                        "options": {
                            "temperature": 0.55,
                            "num_ctx": 1024,
                            "num_predict": 160
                        }
                    }
                    request = urllib.request.Request(
                        OLLAMA_URL,
                        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST")
                    with urllib.request.urlopen(request, timeout=180) as response:
                        data = json.loads(response.read().decode("utf-8"))
                    answer = data.get("message", {}).get("content", "").strip()
                    if not answer:
                        answer = "Maaf kijiye, mujhe jawab nahi mila. Dobara pooch kar dekhein."
                    self.history.append({"role": "assistant", "content": answer})
                self.respond(answer)
            except urllib.error.HTTPError as error:
                details = ""
                try:
                    details = error.read().decode("utf-8", errors="replace")[:250]
                except Exception:
                    pass
                self.respond("Ollama ne error diya. CMD mein ollama list check karein. " + details, speak=True)
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                self.respond("Ollama se connection nahi ho raha. Ollama app khol kar dobara koshish karein. " + str(error)[:120], speak=True)
            except Exception as error:
                self.respond("Jawab tayyar karte waqt masla hua: " + str(error)[:160], speak=True)
        threading.Thread(target=worker, daemon=True).start()

    def close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = Oyy(window)
    window.protocol("WM_DELETE_WINDOW", app.close)
    window.mainloop()
