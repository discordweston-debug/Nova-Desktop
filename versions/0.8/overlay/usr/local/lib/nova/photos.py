from pathlib import Path
from tools_common import Base, Gtk, GdkPixbuf, button, row

EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}


class Window(Base):
    def __init__(self):
        super().__init__("Nova Photos", 780, 560)
        self.files = []
        self.index = 0
        self.preview = Gtk.Image()
        self.preview.set_size_request(500, 360)
        self.preview.set_hexpand(True)
        self.preview.set_vexpand(True)
        self.box.pack_start(self.preview, True, True, 0)
        self.status = Gtk.Label(label="Choose one or more photos to browse.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.box.pack_start(row(button("Open photos", self.choose),
                                button("Previous", lambda _: self.move(-1)),
                                button("Next", lambda _: self.move(1))), False, False, 0)

    def choose(self, _):
        paths = self.file(multiple=True)
        if not paths:
            return
        self.files = [Path(p) for p in paths if Path(p).suffix.lower() in EXTENSIONS]
        self.index = 0
        if not self.files:
            self.message("Choose image files such as PNG, JPEG or WebP.", True)
            return
        self.show_photo()

    def move(self, amount):
        if self.files:
            self.index = (self.index + amount) % len(self.files)
            self.show_photo()

    def show_photo(self):
        path = self.files[self.index]
        try:
            image = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 720, 390, True)
            self.preview.set_from_pixbuf(image)
            self.status.set_text(f"{path.name} · {self.index + 1} of {len(self.files)}")
        except Exception as error:
            self.message(error, True)
