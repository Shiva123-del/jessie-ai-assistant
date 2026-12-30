import os
import subprocess
import tempfile
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from confirm import ask

load_dotenv()
client = genai.Client()


def look_at_screen(question: str) -> str:
    """Takes one screenshot of the user's Mac screen and answers a question about it.
    Use only when the user asks you to look at the screen or give ideas about their work."""
    return ask("Should I look at your screen?", lambda: _look(question))


def _look(question):
    print("[eyes] looking in 5 seconds... open the window you want me to see")
    time.sleep(5)

    path = os.path.join(tempfile.gettempdir(), "jessie_screen.jpg")
    subprocess.run(["screencapture", "-x", "-t", "jpg", path])
    if not os.path.exists(path):
        return "I could not take the screenshot."

    with open(path, "rb") as file:
        image = file.read()
    os.remove(path)

    reply = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[types.Part.from_bytes(data=image, mime_type="image/jpeg"), question],
    )
    return reply.text