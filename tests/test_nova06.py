"""Run inside an installed Nova session with GTK and the Nova tools available."""
import runpy
import sys
import tempfile
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
sys.path.insert(0, "/usr/local/lib/nova")
import activity
import local_data

with tempfile.TemporaryDirectory() as directory:
    local_data.BASE = Path(directory)
    activity.record("backup")
    assert local_data.read_list("activity.json")[0]["app"] == "backup"

assist = runpy.run_path("/usr/local/bin/nova-assist", run_name="test_assist")
for name in ("backup", "devices", "history", "clipboard"):
    assert assist["intent"]("open " + name) == ("open", name)
print("Nova activity and Assist checks passed")
