import shutil
import subprocess
import uuid
from pathlib import Path
from tools_common import Base, Gtk, button, row
from sound_settings import SOUNDS, read, write

class Window(Base):
    def __init__(self):
        super().__init__("Nova Sounds", 590, 330)
        self.settings = read()
        self.labels = {}
        for kind in ("startup", "notification"):
            label = Gtk.Label(label="", xalign=0)
            self.labels[kind] = label
            self.box.pack_start(label, False, False, 0)
            self.box.pack_start(row(button("Choose sound", lambda _, k=kind: self.choose(k)),
                button("Preview", lambda _, k=kind: self.preview(k)),
                button("Turn off", lambda _, k=kind: self.off(k))), False, False, 0)
        self.box.pack_start(Gtk.Label(label="Sounds are copied into your Nova data folder.", xalign=0), False, False, 0)
        self.refresh()

    def refresh(self):
        for kind, label in self.labels.items():
            path = self.settings.get(kind)
            label.set_text(kind.title() + " · " + (Path(path).name.split("-", 1)[-1] if path else "Off"))

    def choose(self, kind):
        name = self.file()
        if not name:
            return
        try:
            path = Path(name)
            SOUNDS.mkdir(parents=True, exist_ok=True)
            target = SOUNDS/(uuid.uuid4().hex[:8] + "-" + path.name)
            shutil.copy2(path, target)
            self.settings[kind] = str(target)
            write(self.settings)
            self.refresh()
        except OSError as error:
            self.message(error, True)

    def preview(self, kind):
        if self.settings.get(kind):
            subprocess.Popen(["/usr/local/bin/nova-play-sound", kind])

    def off(self, kind):
        self.settings.pop(kind, None)
        try:
            write(self.settings)
            self.refresh()
        except OSError as error:
            self.message(error, True)
