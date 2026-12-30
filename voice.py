import subprocess

VOICE = "Samantha"


def speak(text):
    clean = text.replace("*", "").replace("#", "")
    subprocess.run(["say", "-v", VOICE], input=clean, text=True)