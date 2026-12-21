import json
import os
import tempfile
from pathlib import Path

BASE = Path(os.environ.get("XDG_DATA_HOME", Path.home()/".local/share")) / "nova"

def read_list(name):
    try:
        data = json.loads((BASE/name).read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []

def write_list(name, data):
    BASE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=BASE, delete=False) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
        path = Path(tmp.name)
    try:
        path.replace(BASE/name)
    finally:
        path.unlink(missing_ok=True)
