from datetime import datetime
from pathlib import Path
import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst
from tools_common import Base, Gtk, button, row

Gst.init(None)


class Window(Base):
    def __init__(self):
        super().__init__("Nova Voice", 520, 300)
        self.pipeline = None
        self.box.pack_start(Gtk.Label(label="Record microphone audio to an OGG file in Music/Nova Voice.",
                                      xalign=0, line_wrap=True), False, False, 0)
        self.status = Gtk.Label(label="Ready to record.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.start_button = button("Start recording", self.start)
        self.stop_button = button("Stop and save", self.stop)
        self.stop_button.set_sensitive(False)
        self.box.pack_start(row(self.start_button, self.stop_button), False, False, 0)
        self.connect("destroy", self.cleanup)

    def start(self, _):
        folder = Path.home() / "Music" / "Nova Voice"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / ("Voice recording " + datetime.now().strftime("%Y-%m-%d %H-%M-%S") + ".ogg")
        safe = str(path).replace("\\", "\\\\").replace('"', '\\"')
        try:
            self.pipeline = Gst.parse_launch(
                'pulsesrc ! audioconvert ! audioresample ! vorbisenc ! oggmux ! filesink location="' + safe + '"')
            result = self.pipeline.set_state(Gst.State.PLAYING)
            if result == Gst.StateChangeReturn.FAILURE:
                raise RuntimeError("The microphone could not start. Check audio input settings.")
            self.path = path
            self.status.set_text("Recording to " + path.name)
            self.start_button.set_sensitive(False)
            self.stop_button.set_sensitive(True)
        except Exception as error:
            if self.pipeline is not None:
                self.pipeline.set_state(Gst.State.NULL)
            self.pipeline = None
            self.message(error, True)

    def stop(self, _):
        if self.pipeline is None:
            return
        self.pipeline.send_event(Gst.Event.new_eos())
        bus = self.pipeline.get_bus()
        bus.timed_pop_filtered(5 * Gst.SECOND, Gst.MessageType.EOS | Gst.MessageType.ERROR)
        self.pipeline.set_state(Gst.State.NULL)
        self.pipeline = None
        self.status.set_text("Saved " + str(self.path))
        self.start_button.set_sensitive(True)
        self.stop_button.set_sensitive(False)

    def cleanup(self, *_):
        if self.pipeline is not None:
            self.pipeline.set_state(Gst.State.NULL)
            self.pipeline = None
