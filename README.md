# MY AI ASSISTANT

A first-stage Windows 11 desktop assistant with typed Urdu/English commands and optional Urdu speech recognition.

## Current features
- Opens Chrome, Microsoft Edge, Notepad, Calculator, Paint and File Explorer.
- Opens Google and YouTube.
- Accepts typed commands and microphone input.
- Uses a restricted command allowlist; it does not run arbitrary terminal commands.

## Setup
1. Install Python 3.11 or newer from https://www.python.org/downloads/ and enable **Add Python to PATH**.
2. Download this repository as a ZIP and extract it, or clone it with Git.
3. Run `run.bat`.
4. Allow microphone access in Windows if prompted.

If PyAudio installation fails, install a compatible PyAudio wheel for your Python version, then run `py -m pip install -r requirements.txt` again.

## Example commands
- Chrome kholo
- YouTube kholo
- Notepad kholo
- Calculator kholo
- Google kholo
- Help

## Notes
This is an initial local desktop MVP, not yet a general-purpose conversational AI. Speech recognition uses Google's online recognition service. Text-to-speech uses the Windows/SAPI voices available through pyttsx3; Urdu voice quality depends on installed Windows voices.

Commands that change files, send messages, install software, or shut down the computer are intentionally not enabled.
