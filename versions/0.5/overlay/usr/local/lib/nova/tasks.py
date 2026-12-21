import os
import signal
import subprocess
from pathlib import Path
from tools_common import Base, Gtk, GLib, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Task Manager", 680, 490)
        self.store = Gtk.ListStore(int, str, float, float)
        view = Gtk.TreeView(model=self.store)
        for i, title in enumerate(("PID", "Task", "CPU %", "Memory %")):
            view.append_column(Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=i))
        self.selection = view.get_selection()
        scroll = Gtk.ScrolledWindow()
        scroll.add(view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Refresh", self.refresh), button("End selected task", self.end)), False, False, 0)
        self.refresh()
        timer = GLib.timeout_add_seconds(4, self.refresh)
        self.connect("destroy", lambda _: GLib.source_remove(timer))

    def refresh(self, *_):
        selected = self.selected()
        try:
            result = subprocess.run(["ps","-u",str(os.getuid()),"-o","pid,comm,pcpu,pmem","--sort=-pcpu"],
                                    capture_output=True, text=True, timeout=3)
            self.store.clear()
            for line in result.stdout.splitlines()[1:]:
                fields = line.split(None, 3)
                if len(fields) == 4:
                    pid, name, cpu, mem = fields
                    self.store.append((int(pid), name, float(cpu), float(mem)))
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        return True

    def selected(self):
        model, it = self.selection.get_selected()
        return (model[it][0], model[it][1]) if it else None

    def end(self, _):
        task = self.selected()
        if not task:
            return
        pid, name = task
        if pid in (os.getpid(), os.getppid(), 1):
            self.message("Choose a different task.", True)
            return
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text=f"End {name} (PID {pid})? Unsaved work may be lost.")
        result = dialog.run()
        dialog.destroy()
        if result != Gtk.ResponseType.OK:
            return
        try:
            status = Path(f"/proc/{pid}/status").read_text()
            uid = next(int(line.split()[1]) for line in status.splitlines() if line.startswith("Uid:"))
            if uid != os.getuid():
                raise PermissionError("Only your own tasks can be ended.")
            os.kill(pid, signal.SIGTERM)
        except (OSError, StopIteration, ValueError) as error:
            self.message(error, True)
        self.refresh()
