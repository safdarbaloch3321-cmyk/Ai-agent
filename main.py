import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


APP_COMMANDS = {
    "chrome": ["chrome", "google chrome", "کروم", "گوگل کروم"],
    "edge": ["edge", "microsoft edge", "ایج"],
    "notepad": ["notepad", "نوٹ پیڈ"],
    "calculator": ["calculator", "calc", "کیلکولیٹر"],
    "paint": ["paint", "پینٹ"],
    "explorer": ["file explorer", "explorer", "فائل ایکسپلورر", "فائلیں"],
}

WEBSITE_COMMANDS = {
    "youtube": ["youtube", "یوٹیوب"],
    "google": ["google", "گوگل"],
}


class MyAIAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("MY AI ASSISTANT")
        self.root.geometry("650x480")
        self.root.minsize(520, 400)
        self.engine = None
        if pyttsx3:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 165)
            except Exception:
                self.engine = None

        self.status = tk.StringVar(value="Ready — اپنا command لکھیں یا mic دبائیں۔")
        self.build_ui()
        self.say("السلام علیکم! میں آپ کا کمپیوٹر اسسٹنٹ ہوں۔")

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="MY AI ASSISTANT", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Urdu / English commands • Local Windows controls",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 16))

        self.log = tk.Text(outer, height=14, wrap="word", state="disabled", font=("Segoe UI", 10))
        self.log.pack(fill="both", expand=True, pady=(0, 12))
        self.write("Agent", "السلام علیکم! آپ کیا کھولنا چاہتے ہیں؟")

        row = ttk.Frame(outer)
        row.pack(fill="x")
        self.command = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.command, font=("Segoe UI", 11))
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _event: self.submit())
        ttk.Button(row, text="Send", command=self.submit).pack(side="left")
        ttk.Button(row, text="🎙 Speak", command=self.start_listening).pack(side="left", padx=(8, 0))
        ttk.Label(outer, textvariable=self.status, foreground="#555").pack(anchor="w", pady=(12, 0))
        ttk.Label(
            outer,
            text="Examples: Chrome kholo • YouTube kholo • Notepad kholo • Calculator kholo",
            wraplength=600,
        ).pack(anchor="w", pady=(8, 0))

    def write(self, who, text):
        self.log.configure(state="normal")
        self.log.insert("end", f"{who}: {text}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def say(self, text):
        if not self.engine:
            return
        def speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=speak, daemon=True).start()

    def submit(self):
        text = self.command.get().strip()
        if not text:
            return
        self.command.set("")
        self.write("You", text)
        self.handle_command(text)

    def normalize(self, text):
        return " ".join(text.lower().strip().replace("؟", "").replace("?", "").split())

    def handle_command(self, raw):
        text = self.normalize(raw)
        if any(word in text for word in ["help", "مدد", "کیا کر سکتے"]):
            reply = "میں فی الحال Chrome، Edge، Notepad، Calculator، Paint، File Explorer، Google اور YouTube کھول سکتا ہوں۔"
            self.write("Agent", reply)
            self.say(reply)
            return

        for app, aliases in APP_COMMANDS.items():
            if any(alias in text for alias in aliases):
                try:
                    if app == "chrome":
                        subprocess.Popen(["cmd", "/c", "start", "", "chrome"], shell=False)
                    elif app == "edge":
                        subprocess.Popen(["cmd", "/c", "start", "", "msedge"], shell=False)
                    elif app == "notepad":
                        subprocess.Popen(["notepad.exe"])
                    elif app == "calculator":
                        subprocess.Popen(["calc.exe"])
                    elif app == "paint":
                        subprocess.Popen(["mspaint.exe"])
                    elif app == "explorer":
                        subprocess.Popen(["explorer.exe"])
                    reply = f"{app} کھولنے کی کوشش کر رہا ہوں۔"
                except Exception as exc:
                    reply = f"یہ app نہیں کھل سکی۔ اسے Windows میں چیک کریں۔ ({exc})"
                self.write("Agent", reply)
                self.say(reply)
                return

        for site, aliases in WEBSITE_COMMANDS.items():
            if any(alias in text for alias in aliases):
                url = "https://www.youtube.com" if site == "youtube" else "https://www.google.com"
                webbrowser.open(url)
                reply = f"{site} کھول دیا ہے۔"
                self.write("Agent", reply)
                self.say(reply)
                return

        reply = "یہ command ابھی میرے موجودہ version میں شامل نہیں۔ فی الحال Help لکھ کر supported commands دیکھیں۔"
        self.write("Agent", reply)
        self.say(reply)

    def start_listening(self):
        if sr is None:
            messagebox.showerror("Missing package", "SpeechRecognition install نہیں ہے۔ requirements install کریں۔")
            return
        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        self.status.set("سن رہا ہوں… ابھی بولیں۔")
        try:
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
            self.status.set("آپ کی بات سمجھ رہا ہوں…")
            text = recognizer.recognize_google(audio, language="ur-PK")
            self.root.after(0, lambda: self.write("You (voice)", text))
            self.root.after(0, lambda: self.handle_command(text))
            self.root.after(0, lambda: self.status.set("Command complete."))
        except Exception as exc:
            self.root.after(0, lambda: self.status.set("Voice input نہیں ملا۔ دوبارہ کوشش کریں۔"))
            self.root.after(0, lambda: self.write("System", f"Voice error: {exc}"))

if __name__ == "__main__":
    window = tk.Tk()
    app = MyAIAssistant(window)
    window.mainloop()
