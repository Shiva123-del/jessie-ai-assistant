from brain import think
from voice import speak

print("Jessie is ready. Type bye to stop.")
while True:
    text = input("You: ").strip()
    if text == "bye":
        break
    if text:
        try:
            reply = think(text) or "I have nothing to say."
        except Exception as error:
            print("Problem:", str(error)[:80])
            reply = "I had a problem. Please try again."
        print("Jessie:", reply)
        speak(reply)