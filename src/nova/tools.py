from datetime import datetime
from pathlib import Path


def get_current_time():
    now = datetime.now().astimezone()
    return now.isoformat()


def list_workspace_notes(base_dir="notes"):
    notes_path = Path(base_dir)
    if not notes_path.exists():
        return []
    found = []
    for item in sorted(notes_path.iterdir()):
        if item.is_file() and item.suffix == ".md":
            found.append(item.name)
    return found


def get_kingdom_status(active_mode="jarvis", notes_dir="notes"):
    notes = list_workspace_notes(notes_dir)
    status = {
        "assistant": "Nova",
        "mode": active_mode,
        "notes_count": len(notes),
        "timestamp": get_current_time(),
    }
    return status
