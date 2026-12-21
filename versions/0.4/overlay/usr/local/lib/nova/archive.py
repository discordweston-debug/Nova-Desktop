import os
import tarfile
import zipfile
from pathlib import Path
from tools_common import Base, Gtk, button, row


class Window(Base):
    def __init__(self):
        super().__init__("Nova Archive", 520, 300)
        self.box.pack_start(Gtk.Label(label="Create ZIP files or extract ZIP and TAR archives."), False, False, 0)
        self.box.pack_start(row(button("Create ZIP from files", self.create_files),
            button("Create ZIP from folder", self.create_folder)), False, False, 0)
        self.box.pack_start(button("Extract archive", self.extract), False, False, 0)
        self.status = Gtk.Label(label="")
        self.status.set_line_wrap(True)
        self.box.pack_start(self.status, False, False, 0)

    def create_files(self, _):
        paths = self.file(multiple=True)
        if paths:
            self.create([Path(p) for p in paths])

    def create_folder(self, _):
        path = self.file(folder=True)
        if path:
            self.create([Path(path)])

    def create(self, paths):
        output = self.file(save=True, name="Nova archive.zip")
        if not output:
            return
        target = Path(output).resolve()
        try:
            with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
                for path in paths:
                    items = [path] + (list(path.rglob("*")) if path.is_dir() else [])
                    for item in items:
                        if item.is_symlink() or item.resolve() == target:
                            continue
                        archive.write(item, item.relative_to(path.parent))
            self.status.set_text("Created " + str(target))
        except (OSError, zipfile.BadZipFile) as error:
            self.message(error, True)

    def extract(self, _):
        source = self.file()
        if not source:
            return
        folder = self.file(folder=True)
        if not folder:
            return
        name = Path(source).name
        for suffix in (".tar.gz", ".tar.bz2", ".tar.xz", ".tgz", ".zip", ".tar"):
            if name.lower().endswith(suffix):
                name = name[:-len(suffix)]
                break
        destination = Path(folder) / (name or "Extracted")
        try:
            destination.mkdir(exist_ok=False)
            if zipfile.is_zipfile(source):
                with zipfile.ZipFile(source) as archive:
                    for info in archive.infolist():
                        target = (destination / info.filename).resolve()
                        if not target.is_relative_to(destination.resolve()):
                            raise ValueError("Archive contains a path outside the destination.")
                    archive.extractall(destination)
            elif tarfile.is_tarfile(source):
                with tarfile.open(source) as archive:
                    archive.extractall(destination, filter="data")
            else:
                raise ValueError("Choose a ZIP or TAR archive.")
            self.status.set_text("Extracted to " + str(destination))
        except (OSError, ValueError, tarfile.TarError, zipfile.BadZipFile) as error:
            self.message(error, True)
