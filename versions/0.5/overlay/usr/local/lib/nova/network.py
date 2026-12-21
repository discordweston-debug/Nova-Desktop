import subprocess
from pathlib import Path
from tools_common import Base, Gtk, button

class Window(Base):
    def __init__(self):
        super().__init__("Nova Network Status", 560, 310)
        self.text = Gtk.Label(label="", xalign=0, yalign=0)
        self.text.set_selectable(True)
        self.text.set_line_wrap(True)
        self.box.pack_start(self.text, True, True, 0)
        self.box.pack_start(button("Refresh status", self.refresh), False, False, 0)
        self.refresh()

    def refresh(self, *_):
        try:
            result = subprocess.run(["nmcli","-t","--escape","no","-f","DEVICE,TYPE,STATE,CONNECTION",
                                     "device","status"], capture_output=True, text=True, timeout=5, check=True)
            lines = []
            for line in result.stdout.splitlines():
                parts = line.split(":", 3)
                if len(parts) == 4:
                    dev, kind, state, connection = parts
                    lines.append(f"{dev} · {kind}\n{state} · {connection or 'No connection'}")
            self.text.set_text("\n\n".join(lines) or "No network devices reported.")
        except (OSError, subprocess.SubprocessError):
            lines = []
            for path in Path("/sys/class/net").iterdir():
                try:
                    lines.append(path.name + " · " + (path/"operstate").read_text().strip())
                except OSError:
                    pass
            self.text.set_text("\n".join(lines) or "Network status unavailable.")
