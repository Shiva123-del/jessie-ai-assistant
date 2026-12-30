import subprocess
import threading
import time
import Quartz
from tools import run_applescript, run_in_youtube, skip_ad

running = threading.Event()
CHECK = "var b = document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern'); (b && b.offsetParent) ? 'yes' : 'no'"

def watch():
    while True:
        running.wait()
        chrome_open = subprocess.run(["pgrep", "-x", "Google Chrome"], capture_output=True).returncode == 0
        if chrome_open and run_in_youtube(CHECK) == "yes":
            app = run_applescript('tell application "System Events" to get name of first process whose frontmost is true')
            mouse = Quartz.CGEventGetLocation(Quartz.CGEventCreate(None))
            print("\n[auto skip]", skip_ad())
            Quartz.CGWarpMouseCursorPosition(mouse)
            run_applescript('tell application "System Events" to set frontmost of process "' + app + '" to true')
        time.sleep(2)

threading.Thread(target=watch, daemon=True).start()

def auto_skip(enabled: bool) -> str:
    """Turn automatic YouTube ad skipping on or off."""
    if enabled:
        running.set()
        return "Auto skip is on"
    running.clear()
    return "Auto skip is off"