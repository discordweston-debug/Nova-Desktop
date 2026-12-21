import shutil
from pathlib import Path
import gi
from tools_common import Base, Gtk, button, row
from gi.repository import Gio

VAULT = Path.home()/"Documents"/"Nova Vault"

def available(name):
    path = VAULT/name
    n = 1
    while path.exists():
        path = VAULT/(Path(name).stem + f" ({n})" + Path(name).suffix)
        n += 1
    return path

class Window(Base):
    def __init__(self):
        super().__init__("Nova Vault", 620, 420)
        VAULT.mkdir(parents=True, exist_ok=True)
        self.box.pack_start(Gtk.Label(label="A local file collection. Files are not encrypted.",
                                      xalign=0, wrap=True), False, False, 0)
        self.store = Gtk.ListStore(str, str)
        self.view = Gtk.TreeView(model=self.store)
        self.view.append_column(Gtk.TreeViewColumn("File", Gtk.CellRendererText(), text=0))
        self.view.connect("row-activated", lambda *_: self.open())
        self.selection = self.view.get_selection()
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Add files", self.add_files), button("Open", lambda _: self.open()),
                                button("Export copy", self.export), button("Move to Trash", self.trash)),
                            False, False, 0)
        self.refresh()

    def refresh(self):
        self.store.clear()
        for path in sorted(VAULT.iterdir()):
            if path.is_file():
                self.store.append((path.name, str(path)))

    def selected(self):
        model, it = self.selection.get_selected()
        return Path(model[it][1]) if it else None

    def add_files(self, _):
        for name in self.file(multiple=True):
            try:
                path = Path(name)
                if path.is_file():
                    shutil.copy2(path, available(path.name))
            except OSError as error:
                self.message(error, True)
        self.refresh()

    def open(self):
        path = self.selected()
        if path:
            try:
                Gio.AppInfo.launch_default_for_uri(path.as_uri(), None)
            except Exception as error:
                self.message(error, True)

    def export(self, _):
        path = self.selected()
        folder = self.file(folder=True) if path else None
        if folder:
            try:
                target = Path(folder)/path.name
                if target.exists():
                    raise FileExistsError("A file with this name already exists.")
                shutil.copy2(path, target)
            except OSError as error:
                self.message(error, True)

    def trash(self, _):
        path = self.selected()
        if not path:
            return
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text="Move this Vault copy to Trash?\n" + path.name)
        result = dialog.run()
        dialog.destroy()
        if result == Gtk.ResponseType.OK:
            try:
                Gio.File.new_for_path(str(path)).trash(None)
                self.refresh()
            except Exception as error:
                self.message(error, True)
