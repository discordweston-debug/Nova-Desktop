import subprocess
from pathlib import Path
from tools_common import Base, Gtk, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Reader", 720, 520)
        self.status = Gtk.Label(label="Open a text file, PDF or EPUB.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.view = Gtk.TextView(editable=False, cursor_visible=False)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.view.set_left_margin(18)
        self.view.set_right_margin(18)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Open document", self.open_file), button("Larger text", lambda _: self.zoom(1)),
                                button("Smaller text", lambda _: self.zoom(-1))), False, False, 0)
        self.size = 12

    def zoom(self, delta):
        self.size = min(30, max(8, self.size + delta))
        provider = Gtk.CssProvider()
        provider.load_from_data(f"textview {{ font-size: {self.size}pt; }}".encode())
        self.view.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def open_file(self, _):
        name = self.file()
        if not name:
            return
        path = Path(name)
        try:
            if path.suffix.lower() in (".pdf", ".epub"):
                app = "evince" if path.suffix.lower() == ".pdf" else "foliate"
                subprocess.Popen([app, str(path)])
                self.status.set_text("Opened " + path.name)
            else:
                if path.stat().st_size > 2_000_000:
                    raise ValueError("Choose a text file smaller than 2 MB.")
                text = path.read_text(encoding="utf-8")
                self.view.get_buffer().set_text(text)
                self.status.set_text(path.name)
        except (OSError, UnicodeError, ValueError) as error:
            self.message(error, True)
