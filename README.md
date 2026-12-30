# Oyy — Urdu Windows Desktop Assistant

Oyy is a small floating Windows 11 desktop companion. Say **"Oyy"** / **"اوئے"**, then speak a request. You can say the wake word first and give the command in the next sentence within about 10 seconds.

## Current capabilities

- Small, draggable, always-on-top doll-style avatar in the bottom-right corner, with listening/thinking/speaking indicators.\n- Supports wake word and follow-up command as two separate utterances.
- Starts with the current Windows user after sign-in.
- Speech recognition through Google's online speech-recognition service (microphone audio is sent to Google for transcription).
- Urdu text-to-speech using an installed Windows voice when available.
- Opens supported apps (Chrome, Edge, Notepad, Calculator, Paint, File Explorer, Settings, Control Panel, Task Manager, Word, Excel, VS Code).
- Opens common websites, Google search results, and existing file/folder paths when a full path is spoken.
- Uses a local Ollama model for general conversation when the model is installed and running.
- Does not expose shell/terminal execution to the AI model and has no Oyy delete, uninstall, format, or overwrite tool.

## Local AI setup (recommended)

Oyy uses **Ollama** with **qwen2.5:3b** for local conversation.

1. Install Ollama for Windows from https://ollama.com/download/windows
2. Open Command Prompt or PowerShell and run:
   ```powershell
   ollama pull qwen2.5:3b
   ```
3. Keep Ollama running. Its local API is normally available at `http://127.0.0.1:11434`.
4. Run Oyy using `run.bat`.

The model download needs internet. Once downloaded, general conversation can run locally. With 8 GB RAM, close memory-heavy applications if the model is slow. The 3B model may still be limited in Urdu quality and reasoning.

## Install Oyy

1. Download this repository as a ZIP and extract it.
2. Run `run.bat` once.
3. Allow microphone access in Windows.
4. Oyy copies itself to `%LOCALAPPDATA%\Oyy` and creates a launcher in the current user's Startup folder.

## Examples

- "Oyy" (wait for the reply), then "Chrome kholo"\n- "Oyy, Chrome kholo"
- "Oyy, Notepad kholo"
- "Oyy, YouTube kholo"
- "Oyy, Google par Python search karo"
- "Oyy, meri Downloads folder kholo" (a full existing path is the most reliable way to open a specific folder)
- "Oyy, tum kaisay ho?"
- "Oyy, C language mein loop kya hota hai?"

Right-click the avatar to pause/resume the microphone or close Oyy.

## Important limitations and privacy

- This is an early version, not a full autonomous computer-use agent. It opens supported apps, websites, search pages, and existing paths; it does **not** yet reliably operate arbitrary buttons, menus, or forms inside every application.
- Speech recognition is online and sends captured speech audio to Google's recognition service. Local Ollama handles AI conversation on the laptop.
- The local AI model is not guaranteed to answer every question correctly and may use significant memory.
- Urdu speech output quality depends on the voices installed in Windows. If no Urdu voice is installed, pronunciation may be poor.
- Oyy itself does not have delete/uninstall/format/overwrite actions and does not run arbitrary terminal commands. However, an application that Oyy opens retains its own capabilities; Oyy cannot guarantee that another app cannot delete files.
- Startup runs after Windows sign-in, not before login.
- The code has not been tested on every laptop or microphone. If the microphone is not detected, send the exact error or a screenshot.

## Requirements

- Windows 11
- Python available as `py` in Command Prompt
- Packages in `requirements.txt`
- Microphone permission
- Internet for Google speech recognition and initial Ollama model download
