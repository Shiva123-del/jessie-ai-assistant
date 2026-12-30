# Jessie: my personal AI voice assistant

Jessie is a voice assistant for macOS with her own animated face. She is written in Python and uses Google's Gemini Live API. I built her step by step with AI help.

## Features
- Voice conversation in English and Hindi, plus typing
- Animated face with lip movement, in its own window
- Opens apps and controls YouTube and Apple Music
- Remembers things you ask her to remember
- File, Chrome tab, window and click controls (still being tested). Deleting, closing tabs and clicking wait for a spoken yes.

## Setup (macOS)
0. Clone this repo to `~/Desktop/Personal_AI_Jessie` (the start script looks there).
1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Create a `.env` file with your own Gemini API key (never commit it), then run `touch memory.txt` and `echo "{}" > contacts.json`.
4. `./start_jessie.command`

macOS will need Microphone, Accessibility and Screen Recording permission for some features.
