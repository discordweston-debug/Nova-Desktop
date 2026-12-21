from pathlib import Path
from tools_common import Base, Gtk, GLib, GdkPixbuf, button, row

EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}

class Window(Base):
    def __init__(self):
        super().__init__("Nova Gallery", 780, 520)
        self.files = []
        self.generation = 0
        self.store = Gtk.ListStore(GdkPixbuf.Pixbuf, str, str)
        self.icons = Gtk.IconView(model=self.store)
        self.icons.set_pixbuf_column(0)
        self.icons.set_text_column(1)
        self.icons.set_item_width(130)
        self.icons.connect("item-activated", self.preview)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.icons)
        self.box.pack_start(scroll, True, True, 0)
        self.status = Gtk.Label(label="Choose a folder of pictures.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.box.pack_start(button("Open folder", self.choose), False, False, 0)

    def choose(self, _):
        folder = self.file(folder=True)
        if not folder:
            return
        try:
            self.files = sorted(p for p in Path(folder).iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS)[:1000]
            self.generation += 1
            self.store.clear()
            self.status.set_text(f"{len(self.files)} pictures · double-click to view")
            GLib.idle_add(self.load_one, 0, self.generation)
        except OSError as error:
            self.message(error, True)

    def load_one(self, index, generation):
        if generation != self.generation or index >= len(self.files):
            return False
        path = self.files[index]
        try:
            thumb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 112, 90, True)
            self.store.append((thumb, path.name, str(path)))
        except GLib.Error:
            pass
        GLib.idle_add(self.load_one, index + 1, generation)
        return False

    def preview(self, _, index):
        it = self.store.get_iter(index)
        if not it:
            return
        path = self.store[it][2]
        try:
            image = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, 1000, 680, True)
            dialog = Gtk.Window(title=Path(path).name, transient_for=self)
            dialog.add(Gtk.Image.new_from_pixbuf(image))
            dialog.show_all()
        except GLib.Error as error:
            self.message(error, True)
