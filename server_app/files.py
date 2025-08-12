import json
import os
from typing import Dict, Any

from .config import ORDER_LOG_FILE, SERVER_NOTE_FILE


def append_order_event(event: Dict[str, Any]) -> None:
    """Append a single JSON event as one line to the server order log."""
    os.makedirs(os.path.dirname(ORDER_LOG_FILE) or '.', exist_ok=True)
    with open(ORDER_LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
        f.flush()


def write_server_note(note: str) -> None:
    """Persist server note to a small JSON file."""
    tmp_path = SERVER_NOTE_FILE + ".tmp"
    data = {"note": note}
    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno()) if hasattr(os, 'fsync') else None
    os.replace(tmp_path, SERVER_NOTE_FILE)


def read_server_note() -> str:
    try:
        with open(SERVER_NOTE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('note', '')
    except FileNotFoundError:
        return ""
    except Exception:
        return ""
