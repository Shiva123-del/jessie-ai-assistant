import json
import os
import re
import subprocess
import time
from urllib.parse import quote_plus
from urllib.request import urlopen
import Quartz

PLAYLIST_FILE = "playlists.json"

# ---------- helpers ----------
def run_applescript(script):
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return (result.stdout + result.stderr).strip()

def run_in_youtube(javascript):
    script = '''tell application "Google Chrome"
    set t to active tab of front window
    if URL of t contains "youtube.com/watch" then return execute t javascript "''' + javascript + '''"
end tell
return "no YouTube video in the front tab"'''
    return run_applescript(script)

def mouse_click(x, y):
    for kind in (Quartz.kCGEventMouseMoved, Quartz.kCGEventLeftMouseDown, Quartz.kCGEventLeftMouseUp):
        event = Quartz.CGEventCreateMouseEvent(None, kind, (x, y), Quartz.kCGMouseButtonLeft)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
        time.sleep(0.2)

def find_video_id(song):
    search = "https://www.youtube.com/results?search_query=" + quote_plus(song)
    try:
        page = urlopen(search).read().decode()
    except Exception as error:
        print("[hand] search error:", error)
        return None
    found = re.search(r'"videoId":"([\w-]{11})"', page)
    return found.group(1) if found else None

def open_in_youtube(link):
    script = '''tell application "Google Chrome"
    repeat with w in windows
        set i to 0
        repeat with t in tabs of w
            set i to i + 1
            if URL of t contains "youtube.com" then
                set URL of t to "''' + link + '''"
                set active tab index of w to i
                set index of w to 1
                activate
                return "ok"
            end if
        end repeat
    end repeat
end tell
return "none"'''
    if run_applescript(script) == "ok":
        return True
    return subprocess.run(["open", "-a", "Google Chrome", link]).returncode == 0

def load_playlists():
    if not os.path.exists(PLAYLIST_FILE):
        return {}
    with open(PLAYLIST_FILE) as file:
        return json.load(file)

def skip_ad():
    find = "var b = document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern'); if (b && b.offsetParent) { var r = b.getBoundingClientRect(); Math.round(window.screenX + r.left + r.width / 2) + ',' + Math.round(window.screenY + window.outerHeight - window.innerHeight + r.top + r.height / 2) } else { 'no skip button right now' }"
    answer = run_in_youtube(find)
    try:
        x, y = [float(n) for n in answer.split(",")]
    except ValueError:
        return "FAILED: " + answer
    run_applescript('tell application "Google Chrome" to activate')
    time.sleep(0.5)
    mouse_click(x, y)
    time.sleep(1.5)
    if run_in_youtube("document.querySelector('.ad-showing') ? 'ad' : 'clear'") == "clear":
        return "Done: ad skipped"
    return "FAILED: the ad is still showing"

# ---------- hands ----------
def open_app(app_name: str) -> str:
    """Open an app on this Mac. Apple Music is named Music."""
    if app_name.lower() == "apple music":
        app_name = "Music"
    print("[hand] opening:", app_name)
    if subprocess.run(["open", "-a", app_name]).returncode == 0:
        return "Opened " + app_name
    return "FAILED to open " + app_name

def remember(fact: str) -> str:
    """Save a fact about Shivam to permanent memory. Use only when he asks you to remember or store something."""
    print("[hand] remembering:", fact)
    with open("memory.txt", "a") as file:
        file.write("\n" + fact)
    return "Saved: " + fact

def play_youtube(song: str) -> str:
    """Play one song or video on YouTube in Google Chrome. Use this also to change to another song."""
    print("[hand] youtube:", song)
    video = find_video_id(song)
    if not video:
        return "FAILED: could not find " + song
    if open_in_youtube("https://www.youtube.com/watch?v=" + video):
        return "Playing " + song
    return "FAILED to open Chrome"

def control_youtube(action: str) -> str:
    """Control the YouTube video open in Chrome. action must be one of: pause, resume, next, skip_ad."""
    print("[hand] control:", action)
    if action == "skip_ad":
        answer = skip_ad()
    else:
        actions = {
            "pause": "document.querySelector('video').pause(); 'ok'",
            "resume": "document.querySelector('video').play(); 'ok'",
            "next": "document.querySelector('.ytp-next-button').click(); 'ok'",
        }
        if action not in actions:
            return "FAILED: I cannot do " + action
        answer = run_in_youtube(actions[action])
    print("[hand] result:", answer)
    return answer

def seek_youtube(seconds: int) -> str:
    """Move the YouTube video. Positive seconds goes forward, negative goes back. Use 10 if no number is given."""
    print("[hand] seek:", seconds)
    javascript = "if (document.querySelector('.ad-showing')) { 'an ad is playing' } else { document.querySelector('video').currentTime += " + str(int(seconds)) + "; 'ok' }"
    answer = run_in_youtube(javascript)
    print("[hand] result:", answer)
    return answer

def create_playlist(name: str, songs: list[str]) -> str:
    """Create a playlist, or add songs to an existing one."""
    print("[hand] playlist:", name, songs)
    playlists = load_playlists()
    playlists.setdefault(name.lower(), []).extend(songs)
    with open(PLAYLIST_FILE, "w") as file:
        json.dump(playlists, file, indent=2)
    return "Saved playlist " + name

def play_playlist(name: str) -> str:
    """Play a saved playlist on YouTube."""
    print("[hand] play playlist:", name)
    playlists = load_playlists()
    songs = playlists.get(name.lower())
    if not songs:
        return "No such playlist. Saved ones: " + ", ".join(playlists)
    videos = [v for v in (find_video_id(s) for s in songs) if v]
    if videos and open_in_youtube("https://www.youtube.com/watch_videos?video_ids=" + ",".join(videos)):
        return "Playing playlist " + name
    return "FAILED to play playlist"