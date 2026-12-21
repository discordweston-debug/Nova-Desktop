import os
import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst
from tools_common import Base, Gtk, button, row
Gst.init(None)

class Window(Base):
    def __init__(self):
        super().__init__("Nova Recorder", 530, 290)
        self.pipeline = None
        self.closing = False
        self.mic = Gtk.CheckButton(label="Include microphone audio")
        self.box.pack_start(self.mic, False, False, 0)
        self.status = Gtk.Label(label="Ready to record the desktop to WebM.", xalign=0, wrap=True)
        self.box.pack_start(self.status, False, False, 0)
        self.start = button("Start recording", self.begin)
        self.stop = button("Stop recording", self.end)
        self.stop.set_sensitive(False)
        self.box.pack_start(row(self.start, self.stop), False, False, 0)
        self.connect("delete-event", self.close)

    def begin(self, _):
        path = self.file(save=True, name="Nova recording.webm")
        if not path:
            return
        try:
            pipeline = ("ximagesrc use-damage=0 show-pointer=true ! video/x-raw,framerate=15/1 ! "
                "videoconvert ! queue ! vp8enc deadline=1 cpu-used=6 ! queue ! "
                "webmmux name=mux ! filesink name=output")
            if self.mic.get_active():
                pipeline += " pulsesrc ! audioconvert ! audioresample ! vorbisenc ! queue ! mux."
            self.pipeline = Gst.parse_launch(pipeline)
            self.pipeline.get_by_name("output").set_property("location", path)
            bus = self.pipeline.get_bus()
            bus.add_signal_watch()
            bus.connect("message", self.on_message)
            result = self.pipeline.set_state(Gst.State.PLAYING)
            if result == Gst.StateChangeReturn.FAILURE:
                raise RuntimeError("Recording could not start.")
            self.status.set_text("Recording desktop · " + os.path.basename(path))
            self.start.set_sensitive(False)
            self.stop.set_sensitive(True)
            self.mic.set_sensitive(False)
        except Exception as error:
            self.cleanup()
            self.message(error, True)

    def end(self, _):
        if self.pipeline:
            self.status.set_text("Finishing recording…")
            self.stop.set_sensitive(False)
            self.pipeline.send_event(Gst.Event.new_eos())

    def on_message(self, _, msg):
        if msg.type == Gst.MessageType.EOS:
            self.cleanup()
            self.status.set_text("Recording saved.")
            if self.closing:
                self.destroy()
        elif msg.type == Gst.MessageType.ERROR:
            error, _ = msg.parse_error()
            self.cleanup()
            self.status.set_text("Recording failed.")
            self.message(error, True)
            if self.closing:
                self.destroy()

    def cleanup(self):
        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)
            self.pipeline = None
        self.start.set_sensitive(True)
        self.stop.set_sensitive(False)
        self.mic.set_sensitive(True)

    def close(self, *_):
        if self.pipeline:
            self.closing = True
            self.end(None)
            return True
        return False
