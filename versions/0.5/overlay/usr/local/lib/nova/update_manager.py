import subprocess
import threading
from pathlib import Path
from tools_common import Base, Gtk, GLib, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Update Manager", 630, 420)
        self.live = "boot=live" in Path("/proc/cmdline").read_text().split()
        self.status = Gtk.Label(label="Check for available package updates.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.view = Gtk.TextView(editable=False, monospace=True)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.check = button("Check updates", self.check_updates)
        self.install = button("Install updates", self.confirm)
        self.install.set_sensitive(False)
        self.box.pack_start(row(self.check, self.install,
            button("View log", lambda _: subprocess.Popen(["/usr/local/bin/nova-tools","updates"]))), False, False, 0)
        self.closed = False
        self.connect("destroy", lambda _: setattr(self, "closed", True))

    def check_updates(self, _):
        self.run("refresh")

    def confirm(self, _):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text="Install the available system updates?")
        result = dialog.run()
        dialog.destroy()
        if result == Gtk.ResponseType.OK:
            self.run("upgrade")

    def run(self, action):
        self.check.set_sensitive(False)
        self.install.set_sensitive(False)
        self.status.set_text("Working. Complete the administrator prompt if shown.")
        def worker():
            try:
                can_sudo = subprocess.run(["sudo","-n","true"], capture_output=True).returncode == 0
                prefix = ["sudo","-n"] if can_sudo else ["pkexec"]
                result = subprocess.run([*prefix, "/usr/local/libexec/nova-package", action],
                                        capture_output=True, text=True)
                if result.returncode:
                    raise RuntimeError((result.stderr or result.stdout)[-500:] or "Action canceled.")
                listing = subprocess.run(["apt","list","--upgradable"], capture_output=True, text=True)
                text = "\n".join(listing.stdout.splitlines()[1:]) or "No updates listed."
                status = "Check complete." if action == "refresh" else "Update complete."
                if self.live:
                    status += " Live sessions cannot install system updates permanently."
                GLib.idle_add(self.done, status, text)
            except (OSError, RuntimeError) as error:
                GLib.idle_add(self.done, "Update action failed.", str(error))
        threading.Thread(target=worker, daemon=True).start()

    def done(self, status, text):
        if not self.closed:
            self.status.set_text(status)
            self.view.get_buffer().set_text(text)
            self.check.set_sensitive(True)
            self.install.set_sensitive(not self.live and text != "No updates listed." and status != "Update action failed.")
        return False
