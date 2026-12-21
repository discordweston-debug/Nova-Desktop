import json
import shutil
import datetime
from pathlib import Path
from tools_common import Base, Gtk, button, row

CONFIG = Path.home() / ".config/nova"
FILES = ("desktop.json", "profile.json", "assist-preferences.json")

class Window(Base):
    def __init__(self):
        super().__init__("Nova Recovery", 550, 330)
        self.box.pack_start(Gtk.Label(label="Back up or restore Nova preferences.", wrap=True), False, False, 0)
        self.box.pack_start(row(button("Export backup", self.export), button("Restore backup", self.restore)),
                            False, False, 0)
        self.box.pack_start(button("Reset Nova preferences", self.reset), False, False, 0)
        self.status = Gtk.Label(label="Your documents and installed apps are unchanged.", wrap=True)
        self.box.pack_start(self.status, False, False, 0)

    def confirm(self, text):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                   buttons=Gtk.ButtonsType.OK_CANCEL, text=text)
        result = dialog.run()
        dialog.destroy()
        return result == Gtk.ResponseType.OK

    def export(self, _):
        path = self.file(save=True, name="Nova preferences.json")
        if not path:
            return
        try:
            data = {name:json.loads((CONFIG/name).read_text()) for name in FILES if (CONFIG/name).exists()}
            Path(path).write_text(json.dumps({"nova_preferences":data}, indent=2))
            self.status.set_text("Backup saved.")
        except (OSError, ValueError) as error:
            self.message(error, True)

    def restore(self, _):
        path = self.file()
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text())["nova_preferences"]
            if not isinstance(data, dict) or any(k not in FILES or not isinstance(v, dict) for k,v in data.items()):
                raise ValueError("This is not a Nova preferences backup.")
            if not self.confirm("Restore these Nova preferences?"):
                return
            self.archive_current()
            CONFIG.mkdir(parents=True, exist_ok=True)
            for name, value in data.items():
                (CONFIG/name).write_text(json.dumps(value, indent=2))
            self.status.set_text("Preferences restored. Reopen apps to use them.")
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.message(error, True)

    def archive_current(self):
        existing = [CONFIG/name for name in FILES if (CONFIG/name).exists()]
        if existing:
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = CONFIG / "backups" / stamp
            backup.mkdir(parents=True)
            for path in existing:
                shutil.move(str(path), backup/path.name)

    def reset(self, _):
        if self.confirm("Reset Nova preferences? A backup will be kept."):
            try:
                self.archive_current()
                self.status.set_text("Preferences reset. A backup is in ~/.config/nova/backups.")
            except OSError as error:
                self.message(error, True)
