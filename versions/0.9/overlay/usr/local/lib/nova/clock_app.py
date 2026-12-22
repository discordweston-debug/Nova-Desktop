from datetime import datetime
import time
from tools_common import Base, Gtk, GLib, button, row


class Window(Base):
    def __init__(self):
        super().__init__("Nova Clock", 520, 380)
        self.started = None
        self.elapsed = 0
        self.running = False
        self.clock_label = Gtk.Label()
        self.clock_label.set_markup("<span size='xx-large' weight='bold'>00:00:00</span>")
        self.box.pack_start(self.clock_label, True, True, 0)
        self.date_label = Gtk.Label()
        self.box.pack_start(self.date_label, False, False, 0)
        self.timer_label = Gtk.Label(label="Stopwatch  00:00", xalign=0)
        self.box.pack_start(self.timer_label, False, False, 0)
        self.box.pack_start(row(button("Start", self.toggle), button("Reset", self.reset)), False, False, 0)
        GLib.timeout_add_seconds(1, self.tick)
        self.tick()

    def toggle(self, widget):
        if self.running:
            self.elapsed += time.monotonic() - self.started
            self.running = False
            widget.set_label("Resume")
        else:
            self.started = time.monotonic()
            self.running = True
            widget.set_label("Pause")

    def reset(self, _):
        self.elapsed = 0
        if self.running:
            self.started = time.monotonic()
        self.timer_label.set_text("Stopwatch  00:00")

    def tick(self):
        now = datetime.now()
        self.clock_label.set_markup("<span size='xx-large' weight='bold'>" + now.strftime("%I:%M:%S %p") + "</span>")
        self.date_label.set_text(now.strftime("%A, %B %d, %Y"))
        seconds = self.elapsed + (time.monotonic() - self.started if self.running else 0)
        self.timer_label.set_text("Stopwatch  %02d:%02d" % (int(seconds) // 60, int(seconds) % 60))
        return True
