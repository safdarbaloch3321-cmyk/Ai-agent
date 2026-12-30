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
    import sounddevice as sd
except ImportError:
    sd = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

APPS = {
    "chrome": ["chrome", "google chrome", "کروم", "گوگل کروم"],
    "edge": ["edge", "microsoft edge", "ایج"],
    "notepad": ["notepad", "نوٹ پیڈ"],
    "calculator": ["calculator", "calc", "کیلکولیٹر"],
    "paint": ["paint", "پینٹ"],
    "explorer": ["file explorer", "explorer", "فائل ایکسپلورر", "فائلیں"],
}
SITES = {"youtube": ["youtube", "یوٹیوب"], "google": ["google", "گوگل"]}


class Assistant:
    def __init__(self, root):
        self.root = root
        root.title("MY AI ASSISTANT")
        root.geometry("660x480")
        root.minsize(520, 400)
        self.status = tk.StringVar(value="Ready — اپنا command لکھیں یا mic دبائیں۔")
        self.voice = None
        if pyttsx3:
            try:
                self.voice = pyttsx3.init()
                self.voice.setProperty("rate", 165)
            except Exception:
                pass

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="MY AI ASSISTANT", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Urdu / English • Windows 11").pack(anchor="w", pady=(2, 12))
        self.chat = tk.Text(frame, height=14, wrap="word", state="disabled")
        self.chat.pack(fill="both", expand=True, pady=(0, 10))
        self.add_line("Agent", "السلام علیکم! آپ کیا کھولنا چاہتے ہیں؟")

        row = ttk.Frame(frame)
        row.pack(fill="x")
        self.entry_var = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.entry_var)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self.send())
        ttk.Button(row, text="Send", command=self.send).pack(side="left")
        ttk.Button(row, text="🎙 Speak", command=self.listen).pack(side="left", padx=(8, 0))
        ttk.Label(frame, textvariable=self.status).pack(anchor="w", pady=(10, 0))
        ttk.Label(frame, text="Try: Chrome kholo • YouTube kholo • Notepad kholo • Calculator kholo").pack(anchor="w", pady=(6, 0))

    def add_line(self, who, message):
        self.chat.configure(state="normal")
        self.chat.insert("end", f"{who}: {message}\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def say(self, message):
        if not self.voice:
            return

        def run():
            try:
                self.voice.say(message)
                self.voice.runAndWait()
            except Exception:
                pass

        threading.Thread(target=run, daemon=True).start()

    def send(self):
        text = self.entry_var.get().strip()
        if text:
            self.entry_var.set("")
            self.add_line("You", text)
            self.process(text)

    def process(self, raw):
        text = " ".join(raw.lower().strip().replace("؟", "").split())
        if any(x in text for x in ["help", "مدد", "کیا کر سکتے"]):
            self.respond("میں Chrome، Edge، Notepad، Calculator، Paint، File Explorer، Google اور YouTube کھول سکتا ہوں۔")
            return

        for app, aliases in APPS.items():
            if any(alias in text for alias in aliases):
                try:
                    commands = {
                        "chrome": ["cmd", "/c", "start", "", "chrome"],
                        "edge": ["cmd", "/c", "start", "", "msedge"],
                        "notepad": ["notepad.exe"],
                        "calculator": ["calc.exe"],
                        "paint": ["mspaint.exe"],
                        "explorer": ["explorer.exe"],
                    }
                    subprocess.Popen(commands[app])
                    self.respond(f"{app} کھولنے کی کوشش کر رہا ہوں۔")
                except Exception as error:
                    self.respond(f"یہ app نہیں کھل سکی: {error}")
                return

        for site, aliases in SITES.items():
            if any(alias in text for alias in aliases):
                webbrowser.open("https://www.youtube.com" if site == "youtube" else "https://www.google.com")
                self.respond(f"{site} کھول دیا ہے۔")
                return

        self.respond("یہ command ابھی شامل نہیں۔ Supported commands کے لیے Help لکھیں۔")

    def respond(self, message):
        self.add_line("Agent", message)
        self.say(message)

    def listen(self):
        if sr is None:
            messagebox.showerror("Missing package", "SpeechRecognition install نہیں ہے۔ run.bat دوبارہ چلائیں۔")
            return
        if sd is None:
            messagebox.showerror("Missing package", "sounddevice install نہیں ہے۔ run.bat دوبارہ چلائیں۔")
            return
        threading.Thread(target=self._listen_worker, daemon=True).start()

    def _listen_worker(self):
        self.root.after(0, lambda: self.status.set("سن رہا ہوں… اب 6 seconds تک بولیں۔"))
        try:
            sample_rate = 16000
            duration = 6
            with sd.RawInputStream(
                samplerate=sample_rate,
                blocksize=0,
                dtype="int16",
                channels=1,
            ) as stream:
                audio_bytes, overflowed = stream.read(sample_rate * duration)

            audio = sr.AudioData(bytes(audio_bytes), sample_rate, 2)
            recognizer = sr.Recognizer()
            heard = recognizer.recognize_google(audio, language="ur-PK")
            self.root.after(0, lambda: self.add_line("You (voice)", heard))
            self.root.after(0, lambda: self.process(heard))
            self.root.after(0, lambda: self.status.set("Command complete."))
        except Exception as error:
            error_message = str(error)
            self.root.after(0, lambda: self.status.set("Voice input نہیں ملا؛ دوبارہ کوشش کریں۔"))
            self.root.after(0, lambda msg=error_message: self.add_line("System", f"Voice error: {msg}"))


if __name__ == "__main__":
    root = tk.Tk()
    Assistant(root)
    root.mainloop()
