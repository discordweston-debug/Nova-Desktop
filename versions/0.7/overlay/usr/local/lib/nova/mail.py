import subprocess
from tools_common import Base, Gtk, button, row

class Window(Base):
    def __init__(self):
        super().__init__("Nova Mail", 500, 260)
        self.box.pack_start(Gtk.Label(label="Read and send email with Thunderbird.", xalign=0), False, False, 0)
        self.box.pack_start(Gtk.Label(label="Set up your email account in Thunderbird the first time.",
                                      xalign=0, wrap=True), False, False, 0)
        self.box.pack_start(row(button("Open mail", lambda _: self.open(False)),
                                button("Compose", lambda _: self.open(True))), False, False, 0)

    def open(self, compose):
        try:
            subprocess.Popen(["thunderbird", *(["-compose"] if compose else [])])
        except OSError as error:
            self.message(error, True)
