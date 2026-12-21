import getpass
import json
from pathlib import Path
from tools_common import Base, Gtk, button

CONFIG = Path.home() / ".config/nova"
PROFILE = CONFIG / "profile.json"

class Window(Base):
    def __init__(self):
        super().__init__("Nova User Profile", 490, 270)
        self.box.pack_start(Gtk.Label(label="Linux account · " + getpass.getuser()), False, False, 0)
        self.box.pack_start(Gtk.Label(label="Nova display name"), False, False, 0)
        self.name = Gtk.Entry()
        try:
            value = json.loads(PROFILE.read_text()).get("display_name", "")
        except (OSError, ValueError):
            value = ""
        self.name.set_text(value)
        self.box.pack_start(self.name, False, False, 0)
        self.box.pack_start(button("Save profile", self.save), False, False, 0)

    def save(self, _):
        try:
            CONFIG.mkdir(parents=True, exist_ok=True)
            PROFILE.write_text(json.dumps({"display_name":self.name.get_text().strip()[:80]}, indent=2))
            self.message("Nova profile saved.")
        except OSError as error:
            self.message(error, True)
