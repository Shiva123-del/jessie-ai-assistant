"""Voice yes/no. A risky action runs only when Shivam himself says or types yes."""
import re
import time

YES = {"yes", "yeah", "yep", "yup", "haan", "han", "हाँ", "हां"}
NO = {"no", "nope", "not", "don't", "dont", "cancel", "stop", "nahi", "नहीं", "मत"}
pending = None


def ask(question: str, action) -> str:
    """Hold an action until he answers."""
    global pending
    if not pending or pending["question"] != question:
        pending = {"question": question, "action": action, "armed": False, "time": time.time()}
    return (f"NOT DONE YET. Ask him aloud: '{question} Yes or no, sir?' "
            "Do not call this tool again and do not say it is done. "
            "The system does it after he says yes. When he answers, say only 'Okay' and wait.")


def answer(said: str):
    """Check his words. Returns a note for Jessie, or None to keep waiting."""
    global pending
    if not pending:
        return None
    if time.time() - pending["time"] > 90:
        pending = None
        return "SYSTEM NOTE: the question expired. Nothing was done."
    words = set(re.findall(r"[a-z']+|[\u0900-\u097F]+", said.lower().replace("’", "'")))
    if not words or len(said.split()) > 6:
        return None
    if words & NO:
        pending = None
        return "SYSTEM NOTE: he said no. Nothing was done."
    if words & YES:
        action, pending = pending["action"], None
        try:
            return "SYSTEM NOTE: he said yes. Result: " + str(action())
        except Exception as error:
            return "SYSTEM NOTE: it failed: " + str(error)
    return None


def turn_over(said: str):
    """Called after each conversation turn. The turn that asked is never the answer."""
    if pending and not pending["armed"]:
        pending["armed"] = True
        return None
    return answer(said)
