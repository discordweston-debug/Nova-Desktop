import json
import os
from pathlib import Path

SETTINGS = Path(os.environ.get("XDG_CONFIG_HOME", Path.home()/".config"))/"nova/sounds.json"
SOUNDS = Path(os.environ.get("XDG_DATA_HOME", Path.home()/".local/share"))/"nova/sounds"

def read():
    try:
        data = json.loads(SETTINGS.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def write(data):
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    tmp = SETTINGS.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(SETTINGS)
