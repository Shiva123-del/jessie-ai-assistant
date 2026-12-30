import json
import subprocess
import time
from urllib.parse import quote
from tools import run_applescript

def find_number(name):
    with open("contacts.json") as file:
        return json.load(file).get(name.lower().strip())

def whatsapp_message(name: str, message: str) -> str:
    """Send a WhatsApp message to a saved contact. The app asks Shivam to confirm before sending."""
    number = find_number(name)
    if not number:
        return "FAILED: " + name + " is not in contacts.json"
    print("\nTo:", name, "\nMessage:", message)
    if input("Send? (yes/no): ").strip().lower() != "yes":
        return "Cancelled. Not sent."
    subprocess.run(["open", "whatsapp://send?phone=" + number + "&text=" + quote(message)])
    time.sleep(4)
    front = run_applescript('tell application "System Events" to get name of first process whose frontmost is true')
    if "WhatsApp" not in front:
        return "FAILED: WhatsApp did not come to the front. Not sent."
    error = run_applescript('tell application "System Events" to key code 36')
    if error:
        return "FAILED: " + error
    return "Pressed send. Please check WhatsApp."

def whatsapp_open_chat(name: str) -> str:
    """Open a contact's WhatsApp chat. Use this for audio or video calls; Shivam presses the call button himself."""
    number = find_number(name)
    if not number:
        return "FAILED: " + name + " is not in contacts.json"
    subprocess.run(["open", "whatsapp://send?phone=" + number])
    return "Opened the chat. Shivam must press the call button."