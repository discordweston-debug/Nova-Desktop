import datetime
import json
import os
import shutil
import tempfile
import threading
from pathlib import Path
from tools_common import Base, Gtk, GLib, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Backup", 620, 320)
        self.cancelled = threading.Event()
        self.busy = self.closed = False
        self.status = Gtk.Label(label="Back up a folder or restore a Nova backup into a new folder.", xalign=0, wrap=True)
        self.box.pack_start(self.status, False, False, 0)
        self.progress = Gtk.ProgressBar(show_text=True)
        self.box.pack_start(self.progress, False, False, 0)
        self.backup = button("Back up folder", lambda _: self.choose(False))
        self.restore = button("Restore backup", lambda _: self.choose(True))
        self.stop = button("Cancel", self.cancel)
        self.stop.set_sensitive(False)
        self.box.pack_start(row(self.backup, self.restore, self.stop), False, False, 0)
        self.connect("delete-event", self.on_close)

    def choose(self, restore):
        source = self.file(folder=True)
        if not source:
            return
        source = Path(source).resolve()
        if restore:
            try:
                manifest = json.loads((source/"manifest.json").read_text(encoding="utf-8"))
                if manifest.get("format") != "nova-backup-1" or not (source/"files").is_dir():
                    raise ValueError("Choose a Nova backup folder containing manifest.json and files.")
                source = source/"files"
            except (OSError, ValueError, AttributeError) as error:
                self.message(error, True)
                return
        destination = self.file(folder=True)
        if not destination:
            return
        destination = Path(destination).resolve()
        if destination == source or source in destination.parents:
            self.message("Choose a destination outside the source folder.", True)
            return
        self.cancelled.clear()
        self.busy = True
        self.backup.set_sensitive(False)
        self.restore.set_sensitive(False)
        self.stop.set_sensitive(True)
        self.progress.set_fraction(0)
        self.status.set_text("Preparing files…")
        threading.Thread(target=self.copy, args=(source, destination, restore), daemon=True).start()

    def copy(self, source, destination, restore):
        target = None
        errors = []
        count = 0
        try:
            files = []
            dirs = []
            for root, names, entries in os.walk(source, followlinks=False, onerror=lambda e: errors.append(str(e))):
                if self.cancelled.is_set():
                    break
                root = Path(root)
                names[:] = [n for n in names if not (root/n).is_symlink()]
                dirs.append(root.relative_to(source))
                for name in entries:
                    path = root/name
                    if not path.is_symlink() and path.is_file():
                        files.append(path)
            if self.cancelled.is_set():
                raise InterruptedError("Canceled.")
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            prefix = ("Nova Restore " if restore else "Nova Backup ") + stamp + " "
            target = Path(tempfile.mkdtemp(prefix=prefix, dir=destination))
            folder = target if restore else target/"files"
            folder.mkdir(exist_ok=True)
            for directory in dirs:
                (folder/directory).mkdir(parents=True, exist_ok=True)
            for path in files:
                if self.cancelled.is_set():
                    raise InterruptedError("Canceled.")
                try:
                    shutil.copy2(path, folder/path.relative_to(source), follow_symlinks=False)
                    count += 1
                except OSError as error:
                    errors.append(str(error))
                GLib.idle_add(self.advance, count, len(files))
            if not restore:
                (target/"manifest.json").write_text(json.dumps({"format":"nova-backup-1",
                    "created":stamp, "source_name":source.name, "files_copied":count,
                    "errors":len(errors)}, indent=2), encoding="utf-8")
            status = f"Copied {count} files to {target}"
            if errors:
                status += f" · {len(errors)} items could not be copied."
        except (OSError, ValueError) as error:
            status = str(error) + (f" Partial folder: {target}" if target else "")
        GLib.idle_add(self.done, status)

    def advance(self, count, total):
        if not self.closed:
            self.progress.set_fraction(count/max(1, total))
            self.progress.set_text(f"{count} / {total} files")
        return False

    def done(self, status):
        self.busy = False
        if not self.closed:
            self.status.set_text(status)
            self.backup.set_sensitive(True)
            self.restore.set_sensitive(True)
            self.stop.set_sensitive(False)
        return False

    def cancel(self, _):
        self.cancelled.set()
        self.status.set_text("Canceling after the current file…")
        self.stop.set_sensitive(False)

    def on_close(self, *_):
        if self.busy:
            self.cancel(None)
            self.status.set_text("Cancel the operation and wait for it to finish before closing.")
            return True
        self.closed = True
        return False
