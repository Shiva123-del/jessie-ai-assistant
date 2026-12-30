"""The messenger between Jessie's voice (live.py) and her face (the web page)."""
import json
import queue
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8765
ADDRESS = f"127.0.0.1:{PORT}"          # this Mac only
PAGE = Path(__file__).with_name("jessie_ui_pastel.html")

board = {"level": 0.0, "thinking": False, "chat": []}     # the notice board
typed = queue.Queue()                  # messages you typed on the page
held = 0.0                             # when the Talk button was last reported held


# ----- live.py uses these three -----
def set_level(level):
    board["level"] = level             # 0 = quiet, 1 = loud


def set_thinking(on):
    board["thinking"] = on             # True while she is working


def add_chat(who, text):
    board["chat"].append({"who": who, "text": text})


def get_typed():
    return None if typed.empty() else typed.get()


def is_talking():
    return time.time() - held < 1.0   # stops by itself if the page goes away


# ----- the web page talks to this -----
class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != ADDRESS:
            return self.reply(b"", code=403)
        if self.path == "/":
            return self.reply(PAGE.read_bytes(), "text/html")
        if self.path == "/state":
            return self.reply(json.dumps(board).encode())
        self.reply(b"", code=404)

    def do_POST(self):
        # only our own page may send messages, not other websites
        if (self.headers.get("Host") != ADDRESS
                or self.headers.get("X-Jessie") != "yes"
                or self.path not in ("/type", "/talk")):
            return self.reply(b"", code=403)
        size = int(self.headers.get("Content-Length", 0))
        text = self.rfile.read(size).decode().strip()
        if self.path == "/talk":
            global held
            held = time.time() if text == "on" else 0.0
        elif text:
            typed.put(text)
        self.reply(b"{}")

    def log_message(self, *args):      # keep the terminal clean
        pass


def start():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Jessie's face: http://{ADDRESS}")