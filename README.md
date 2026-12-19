# JARVIS Starter — Build 0.1

A local-network assistant dashboard for a Windows PC and Galaxy A54.

## What works in this starter
- Holographic-style browser dashboard
- Typed commands and browser text-to-speech
- Browser speech recognition (best supported in Chrome)
- Local task list saved on the Windows PC
- Restricted Windows shortcuts: Notepad, Calculator, Paint, File Explorer
- PIN check for API requests

## 1. Install on Windows
1. Install Python 3.11 or newer from https://www.python.org/downloads/
2. During setup, enable **Add Python to PATH**.
3. Extract this folder somewhere such as `C:\JARVIS`.
4. Open Command Prompt in the extracted folder.
5. Run:

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

## 2. Set your PIN and start JARVIS
Change `2468` to a PIN you do not use elsewhere. In the same Command Prompt:

```bat
set JARVIS_PIN=change-this-pin
py -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Keep this window open while using JARVIS. On the PC, open:
`http://127.0.0.1:8000`

Enter the PIN when prompted.

## 3. Connect your Galaxy A54
1. Connect the phone and PC to the same trusted home Wi-Fi.
2. On Windows, open Command Prompt and run `ipconfig`.
3. Find the PC's **IPv4 Address** (usually something like `192.168.1.25`).
4. On the phone, open Chrome and visit `http://PC-IP:8000`, replacing PC-IP with that address.
5. Enter the same JARVIS PIN.

If Windows Firewall asks, allow Python on **Private networks only**. Do not expose port 8000 to the public internet or set up router port forwarding.

## 4. Try it
Type or say:
- "Hello JARVIS"
- "What time is it?"
- "What's the date?"
- "What can you do?"

Use Task Matrix to add tasks. Use the approved shortcut buttons to open the listed Windows apps.

## Important limitations
This is a safe starter, not a full autonomous agent. It does not have unrestricted access to files, shell commands, accounts, camera, microphone recording, or smart-home devices. The microphone is activated only when you press Start Voice. Speech recognition depends on browser support and may use the browser vendor's speech service.

## Next development stages
1. Add an AI provider (requires a separate API key and may incur usage charges) or a local model.
2. Add user-approved file search and app integrations.
3. Add optional wake-word detection and more robust voice handling.
4. Add phone notifications and secure remote access only after the local version works.
