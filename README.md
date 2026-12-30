# Oyy — Urdu Windows Desktop Assistant

Oyy is a small floating Windows desktop assistant. It is designed to start with Windows, listen for its wake word, and respond to supported Urdu/Roman Urdu/English commands.

## What it currently does

- Shows a small always-on-top Oyy character window that can be dragged around the desktop.
- Starts automatically at Windows sign-in by creating an Oyy launcher in the current user's Startup folder.
- Listens continuously while active; say **"Oyy"** / **"اوئے"** to activate a command.
- Understands supported requests to open common apps, installed apps listed by Windows, existing file/folder paths, and a few websites.
- Uses a pause button to stop microphone listening temporarily.
- Does not include a file-delete, uninstall, format, or overwrite command.
- Does not execute arbitrary terminal commands from speech.

## Setup

1. Download this repository as a ZIP and extract it.
2. Run `run.bat` once. It copies Oyy into `%LOCALAPPDATA%\\Oyy` so the startup shortcut does not depend on the extracted ZIP folder staying in place.
3. Allow microphone access in Windows if asked.
4. Oyy creates a launcher in your Windows Startup folder. On later Windows sign-ins, it starts automatically; you do not need to run `run.bat` again.

## Example

- "Oyy, Chrome kholo"
- "اوئے، کیلکولیٹر کھولو"
- "Oyy, Settings kholo"
- "Oyy, YouTube kholo"
- "Oyy, C:\\Users\\YourName\\Downloads kholo" (replace with an existing path)

Say only "Oyy" first if you want to get its attention, then give your command.

## Important limitations and privacy

- Speech recognition currently uses Google's online speech-recognition service. Microphone audio is sent to that service for transcription; this is not fully offline.
- The Urdu voice output depends on Urdu voices installed in Windows. If Windows has no Urdu text-to-speech voice, Oyy may speak with another available voice or may not speak Urdu naturally.
- Oyy can search Windows' installed-app catalogue and open a matching app, but it cannot guarantee that every app or every spoken phrase will be recognized.
- Oyy is an app launcher and basic voice-command prototype, not yet a full general-purpose AI that can operate every control inside every application.
- Oyy itself has no delete/uninstall/format/overwrite feature. However, opening another application does not remove that application's own capabilities; Oyy cannot guarantee that a separately opened app is unable to delete files.
- The pause button visibly stops microphone listening. Close Oyy to stop it completely.

## Requirements

Python and the packages in `requirements.txt` are required. Microphone access and an internet connection are needed for online speech recognition.
