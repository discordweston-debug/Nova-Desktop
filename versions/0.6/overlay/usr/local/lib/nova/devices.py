import json
import subprocess
from tools_common import Base, Gtk, button

class Window(Base):
    def __init__(self):
        super().__init__("Nova Devices", 640, 430)
        self.view = Gtk.TextView(editable=False, monospace=True, cursor_visible=False)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(button("Refresh devices", self.refresh), False, False, 0)
        self.refresh()

    def refresh(self, _=None):
        lines = ["Storage devices"]
        try:
            result = subprocess.run(["lsblk", "-J", "-o", "NAME,TYPE,SIZE,MODEL,TRAN,MOUNTPOINTS"],
                                    capture_output=True, text=True, timeout=5, check=True)
            def add(dev, indent=""):
                name = dev.get("name", "")
                kind = dev.get("type", "")
                size = dev.get("size", "")
                model = (dev.get("model") or "").strip()
                mounts = ", ".join(x for x in (dev.get("mountpoints") or []) if x)
                lines.append(f"{indent}{name}  {size}  {kind}  {model}  {mounts}")
                for child in dev.get("children", []):
                    add(child, indent + "  ")
            for dev in json.loads(result.stdout).get("blockdevices", []):
                add(dev)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            lines.append("Storage information unavailable: " + str(error))
        for kind in ("sources", "sinks"):
            lines.append("\nAudio " + kind)
            try:
                result = subprocess.run(["pactl", "list", "short", kind], capture_output=True, text=True,
                                        timeout=5, check=True)
                lines.append(result.stdout.strip() or "None reported.")
            except (OSError, subprocess.SubprocessError):
                lines.append("Audio information unavailable.")
        self.view.get_buffer().set_text("\n".join(lines))
