import shutil
import subprocess
from pathlib import Path
from tools_common import Base, Gtk, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Storage", 610, 410)
        self.summary = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.summary)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Refresh", self.refresh), button("Inspect folder", self.inspect)),
                            False, False, 0)
        self.refresh()

    def refresh(self, *_):
        for child in self.summary.get_children():
            child.destroy()
        mounts = ["/", str(Path.home())]
        try:
            data = subprocess.run(["findmnt","-rn","-o","TARGET"], capture_output=True, text=True, timeout=3)
            mounts += [p for p in data.stdout.splitlines() if p.startswith("/media/") or p.startswith("/mnt/")]
        except (OSError, subprocess.SubprocessError):
            pass
        seen = set()
        for path in mounts:
            try:
                disk = shutil.disk_usage(path)
                key = (Path(path).stat().st_dev, disk.total)
                if key in seen:
                    continue
                seen.add(key)
                self.summary.pack_start(Gtk.Label(label=f"{path} · {disk.used/2**30:.1f} / {disk.total/2**30:.1f} GiB",
                    xalign=0), False, False, 0)
                bar = Gtk.ProgressBar(fraction=min(1, disk.used/disk.total), show_text=True)
                bar.set_text(f"{100*disk.used/disk.total:.0f}% used")
                self.summary.pack_start(bar, False, False, 0)
            except (OSError, ZeroDivisionError):
                continue
        self.summary.show_all()

    def inspect(self, _):
        folder = self.file(folder=True)
        if not folder:
            return
        try:
            entries = []
            for path in Path(folder).iterdir():
                try:
                    entries.append((path.stat().st_size if path.is_file() else 0, path.name))
                except OSError:
                    pass
            entries.sort(reverse=True)
            self.message("Largest files directly in this folder\n" +
                         "\n".join(f"{size/2**20:.1f} MiB  {name}" for size,name in entries[:12] if size))
        except OSError as error:
            self.message(error, True)
