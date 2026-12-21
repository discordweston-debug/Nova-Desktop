import subprocess
from pathlib import Path
from tools_common import Base, Gtk, button


class Window(Base):
    def __init__(self):
        super().__init__("Nova PDF", 540, 280)
        self.box.pack_start(Gtk.Label(label="Choose a PDF to open in Document Viewer.", xalign=0), False, False, 0)
        self.status = Gtk.Label(label="PDF files open locally on this computer.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.box.pack_start(button("Open PDF", self.open_pdf), False, False, 0)

    def open_pdf(self, _):
        name = self.file()
        if not name:
            return
        path = Path(name)
        if path.suffix.lower() != ".pdf":
            self.message("Choose a PDF file.", True)
            return
        try:
            subprocess.Popen(["evince", str(path)])
            self.status.set_text("Opened " + path.name)
        except OSError as error:
            self.message(error, True)
