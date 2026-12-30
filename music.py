import json
import subprocess
from urllib.parse import quote_plus
from urllib.request import urlopen
from tools import run_applescript

def clean(text):
    return text.replace("\\", "").replace('"', "")

def music_play_song(song: str) -> str:
    """Search for a song and play it in the Apple Music app. Give only the song name."""
    print("[hand] music song:", song)
    answer = run_applescript('''tell application "Music"
    set found to (search library playlist 1 for "''' + clean(song) + '''")
    if found is {} then return "none"
    play item 1 of found
    return "ok"
end tell''')
    if answer == "ok":
        return "Playing " + song + " from your library"
    if answer != "none":
        return "FAILED: " + answer
    url = "https://itunes.apple.com/search?entity=song&limit=1&country=IN&term=" + quote_plus(song)
    try:
        results = json.load(urlopen(url))["results"]
    except Exception as error:
        return "FAILED: " + str(error)
    if not results:
        return "FAILED: song not found"
    link = results[0]["trackViewUrl"].replace("https://", "music://")
    subprocess.run(["open", link])
    return "Not in your library. I opened it in Apple Music. Shivam must press play."

def music_playlists() -> str:
    """List the playlists in Apple Music."""
    print("[hand] music playlists")
    return run_applescript('tell application "Music" to get name of user playlists')

def music_play_playlist(name: str) -> str:
    """Play a playlist from the Apple Music app."""
    print("[hand] music playlist:", name)
    answer = run_applescript('tell application "Music" to play playlist "' + clean(name) + '"')
    return "Playing " + name if answer == "" else "FAILED: " + answer

def music_control(action: str) -> str:
    """Control Apple Music. action must be one of: pause, resume, next, previous, current."""
    print("[hand] music control:", action)
    commands = {
        "pause": "pause",
        "resume": "play",
        "next": "next track",
        "previous": "previous track",
        "current": 'get (name of current track) & " by " & (artist of current track)',
    }
    if action not in commands:
        return "FAILED: I cannot do " + action
    answer = run_applescript('tell application "Music" to ' + commands[action])
    print("[hand] result:", answer or "ok")
    return answer or "Done: " + action