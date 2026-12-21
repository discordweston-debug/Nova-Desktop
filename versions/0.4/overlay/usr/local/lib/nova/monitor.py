import os
import shutil
import subprocess
from pathlib import Path
from tools_common import Base, Gtk, GLib


def cpu_times():
    values = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:]))
    return sum(values[:8]), values[3] + values[4]


class Window(Base):
    def __init__(self):
        super().__init__("Nova System Monitor", 650, 520)
        self.previous = cpu_times()
        self.bars = {}
        for name in ("CPU", "Memory", "Disk"):
            label = Gtk.Label(label=name)
            label.set_xalign(0)
            self.box.pack_start(label, False, False, 0)
            bar = Gtk.ProgressBar(show_text=True)
            self.box.pack_start(bar, False, False, 0)
            self.bars[name] = bar
        self.box.pack_start(Gtk.Label(label="Processes · highest CPU usage"), False, False, 0)
        self.store = Gtk.ListStore(int, str, float, float)
        view = Gtk.TreeView(model=self.store)
        for i, title in enumerate(("PID", "Process", "CPU %", "Memory %")):
            view.append_column(Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=i))
        scroll = Gtk.ScrolledWindow()
        scroll.add(view)
        self.box.pack_start(scroll, True, True, 0)
        self.update()
        timer = GLib.timeout_add_seconds(2, self.update)
        self.connect("destroy", lambda _: GLib.source_remove(timer))

    def update(self):
        try:
            current = cpu_times()
            total, idle = current[0] - self.previous[0], current[1] - self.previous[1]
            cpu = max(0, min(1, 1 - idle / total)) if total > 0 else 0
            self.previous = current
            mem = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                parts = line.split()
                if len(parts) >= 2:
                    mem[parts[0].rstrip(":")] = int(parts[1])
            used = mem["MemTotal"] - mem.get("MemAvailable", mem["MemFree"])
            disk = shutil.disk_usage("/")
            values = {"CPU": (cpu, f"{cpu*100:.0f}%"),
                      "Memory": (used/mem["MemTotal"], f"{used/1048576:.1f} / {mem['MemTotal']/1048576:.1f} GiB"),
                      "Disk": (disk.used/disk.total, f"{disk.used/2**30:.1f} / {disk.total/2**30:.1f} GiB")}
            for name, (fraction, text) in values.items():
                self.bars[name].set_fraction(fraction)
                self.bars[name].set_text(text)
            result = subprocess.run(["ps", "-eo", "pid,comm,pcpu,pmem", "--sort=-pcpu"],
                                    capture_output=True, text=True, timeout=3)
            self.store.clear()
            for line in result.stdout.splitlines()[1:26]:
                fields = line.split()
                if len(fields) == 4:
                    self.store.append((int(fields[0]), fields[1], float(fields[2]), float(fields[3])))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass
        return True
