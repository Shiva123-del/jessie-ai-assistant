"""Jessie's folder tools. She can look, create, move, rename and open. Delete only moves to Trash, after asking."""
import subprocess
import time
from pathlib import Path

HOME = Path.home()
ALLOWED = [HOME / "Desktop", HOME / "Documents", HOME / "Downloads"]
PROJECT = Path(__file__).resolve().parent      # her own code stays untouched


def _safe(path):
    """Turn 'Desktop/Photos' into a full path, only inside the allowed folders."""
    full = (HOME / Path(path).expanduser()).resolve()
    if not any(full == root or root in full.parents for root in ALLOWED):
        raise ValueError("I can only work inside Desktop, Documents and Downloads.")
    if full == PROJECT or PROJECT in full.parents or full in PROJECT.parents and full not in ALLOWED:
        raise ValueError("I do not touch my own project folder.")
    if any(p.startswith(".") or p.endswith(".app") for p in full.relative_to(HOME).parts):
        raise ValueError("I do not touch hidden files or apps.")
    return full


def _log(text):
    print("[files]", text)
    with open(PROJECT / "moves_log.txt", "a") as file:
        file.write(text + "\n")


def list_folder(folder: str) -> str:
    """List what is inside a folder, for example 'Desktop' or 'Downloads/Photos'."""
    path = _safe(folder)
    names = [p.name + ("/" if p.is_dir() else "")
             for p in sorted(path.iterdir()) if not p.name.startswith(".")]
    return "\n".join(names[:200]) or "The folder is empty."


def create_folder(folder: str) -> str:
    """Create a new folder, for example 'Desktop/Photos'."""
    path = _safe(folder)
    path.mkdir(parents=True, exist_ok=True)
    _log(f"created {path}")
    return "Created " + folder


def move_item(source: str, destination_folder: str) -> str:
    """Move one file or folder into an existing folder, for example source 'Desktop/a.pdf',
    destination_folder 'Desktop/Documents_PDF'. Use only after Shivam agreed to the plan."""
    item, target = _safe(source), _safe(destination_folder)
    if item in ALLOWED:
        return "FAILED: I cannot move a main folder."
    if not item.exists() or not target.is_dir():
        return "FAILED: the file or the destination folder was not found."
    new = target / item.name
    if new.exists():
        return "FAILED: something with that name is already there."
    item.rename(new)
    _log(f"moved {item} -> {new}")
    return f"Moved {item.name} to {destination_folder}"


def rename_item(path: str, new_name: str) -> str:
    """Rename one file or folder. new_name is only the name, not a path."""
    item = _safe(path)
    if item in ALLOWED or "/" in new_name or new_name.startswith("."):
        return "FAILED: that rename is not allowed."
    new = item.with_name(new_name)
    if not item.exists() or new.exists():
        return "FAILED: not found, or that name is already used."
    item.rename(new)
    _log(f"renamed {item} -> {new}")
    return "Renamed to " + new_name


def open_folder(folder: str) -> str:
    """Open a folder or file in Finder so Shivam can see it."""
    path = _safe(folder)
    if subprocess.run(["open", str(path)]).returncode == 0:
        return "Opened " + folder
    return "FAILED to open " + folder


def _to_trash(item):
    """Returns None when it worked, or the reason it failed."""
    from Foundation import NSURL, NSFileManager
    done, _, error = NSFileManager.defaultManager().trashItemAtURL_resultingItemURL_error_(
        NSURL.fileURLWithPath_(str(item)), None, None)
    return None if done else str(error.localizedDescription())


def trash_item(path: str) -> str:
    """Delete a file or folder by moving it to the Trash, so it can be brought back."""
    from confirm import ask
    item = _safe(path)
    if item in ALLOWED or not item.exists():
        return "FAILED: not found, or it is a main folder."

    def trash():
        error = _to_trash(item)
        if error:       # iCloud may not have the file on this Mac yet: fetch and retry
            subprocess.run(["brctl", "download", str(item)])
            time.sleep(3)
            error = _to_trash(item)
        if error:
            return "FAILED: " + error
        _log(f"trashed {item}")
        return "Moved to Trash: " + item.name

    return ask(f"Should I move {item.name} to the Trash?", trash)
