from pathlib import Path
import subprocess
from tools_common import Base, Gtk, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Boot Manager", 540, 310)
        live = "boot=live" in Path("/proc/cmdline").read_text().split()
        mode = "UEFI" if Path("/sys/firmware/efi").exists() else "Legacy BIOS"
        text = f"Current session · {'Live USB' if live else 'Installed system'}\nFirmware mode · {mode}"
        label = Gtk.Label(label=text)
        label.set_xalign(0)
        self.box.pack_start(label, False, False, 0)
        self.box.pack_start(Gtk.Label(label="Restart to choose an entry in the GRUB boot menu.",
                                      wrap=True), False, False, 0)
        self.box.pack_start(row(button("Restart", lambda _: self.power("reboot")),
                                button("Shut down", lambda _: self.power("poweroff"))), False, False, 0)

    def power(self, action):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text="Restart now?" if action == "reboot" else "Shut down now?")
        result = dialog.run()
        dialog.destroy()
        if result == Gtk.ResponseType.OK:
            try:
                subprocess.run(["systemctl", action], check=True, capture_output=True)
            except (OSError, subprocess.CalledProcessError) as error:
                self.message(error, True)
