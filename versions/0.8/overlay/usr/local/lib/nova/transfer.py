import shutil
from pathlib import Path
from tools_common import Base, Gtk, button, row


class Window(Base):
    def __init__(self):
        super().__init__("Nova Transfer", 580, 340)
        self.sources = []
        self.destination = None
        self.box.pack_start(Gtk.Label(label="Copy or move files between folders on this computer.",
                                      xalign=0, line_wrap=True), False, False, 0)
        self.source_label = Gtk.Label(label="No files selected.", xalign=0)
        self.destination_label = Gtk.Label(label="No destination selected.", xalign=0)
        self.box.pack_start(self.source_label, False, False, 0)
        self.box.pack_start(button("Choose files", self.choose_files), False, False, 0)
        self.box.pack_start(self.destination_label, False, False, 0)
        self.box.pack_start(button("Choose destination folder", self.choose_destination), False, False, 0)
        self.box.pack_start(row(button("Copy files", lambda _: self.transfer(False)),
                                button("Move files", lambda _: self.transfer(True))), False, False, 0)
        self.status = Gtk.Label(label="", xalign=0, line_wrap=True)
        self.box.pack_start(self.status, False, False, 0)

    def choose_files(self, _):
        names = self.file(multiple=True)
        if names:
            self.sources = [Path(name) for name in names]
            self.source_label.set_text("Selected " + str(len(self.sources)) + " file(s)")

    def choose_destination(self, _):
        name = self.file(folder=True)
        if name:
            self.destination = Path(name)
            self.destination_label.set_text(str(self.destination))

    def transfer(self, move):
        if not self.sources or self.destination is None:
            self.message("Choose files and a destination folder first.", True)
            return
        completed = 0
        errors = []
        for source in self.sources:
            if not source.is_file():
                errors.append(source.name + ": not a regular file")
                continue
            target = self.destination / source.name
            suffix_number = 0
            while target.exists():
                suffix_number += 1
                label = " (copy)" if suffix_number == 1 else " (copy " + str(suffix_number) + ")"
                target = self.destination / (source.stem + label + source.suffix)
            try:
                if move:
                    shutil.move(str(source), str(target))
                else:
                    shutil.copy2(source, target)
                completed += 1
            except OSError as error:
                errors.append(source.name + ": " + str(error))
        action = "Moved " if move else "Copied "
        self.status.set_text(action + str(completed) + " file(s). " + "; ".join(errors))
