"""Jessie's own window (no Chrome needed)."""
import time
import urllib.request

import webview

URL = "http://127.0.0.1:8765"

for _ in range(30):                      # wait until live.py is ready
    try:
        urllib.request.urlopen(URL)
        break
    except OSError:
        time.sleep(1)

webview.create_window("Jessie", URL, width=1200, height=760, min_size=(1000, 650))
webview.start()
