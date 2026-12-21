import subprocess
import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst
from tools_common import Base, Gtk, GLib, button, row
Gst.init(None)

class Window(Base):
    def __init__(self):
        super().__init__("Nova Video", 760, 510)
        self.player = Gst.ElementFactory.make("playbin", "video")
        self.sink = Gst.ElementFactory.make("gtksink", "video-output")
        if not self.player or not self.sink:
            raise RuntimeError("Video playback components are unavailable.")
        self.player.set_property("video-sink", self.sink)
        self.box.pack_start(self.sink.get_property("widget"), True, True, 0)
        self.playing = False
        self.opened = False
        self.status = Gtk.Label(label="Open a local video file.", xalign=0)
        self.box.pack_start(self.status, False, False, 0)
        self.seek = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.seek.set_draw_value(False)
        self.seek.connect("button-release-event", self.seek_to)
        self.box.pack_start(self.seek, False, False, 0)
        self.box.pack_start(row(button("Open video", self.open_file), button("Play / Pause", self.toggle),
                                button("Open YouTube", self.youtube)), False, False, 0)
        bus = self.player.get_bus()
        bus.add_signal_watch()
        bus.connect("message", self.on_message)
        self.timer = GLib.timeout_add_seconds(1, self.tick)
        self.connect("destroy", self.close)

    def open_file(self, _):
        path = self.file()
        if path:
            self.player.set_state(Gst.State.NULL)
            self.player.set_property("uri", Gst.filename_to_uri(path))
            self.player.set_state(Gst.State.PLAYING)
            self.opened = self.playing = True
            self.status.set_text(path)

    def toggle(self, _):
        if self.opened:
            self.playing = not self.playing
            self.player.set_state(Gst.State.PLAYING if self.playing else Gst.State.PAUSED)

    def seek_to(self, *_):
        ok, duration = self.player.query_duration(Gst.Format.TIME)
        if ok:
            self.player.seek_simple(Gst.Format.TIME, Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT,
                                    int(duration*self.seek.get_value()/100))

    def tick(self):
        ok1, pos = self.player.query_position(Gst.Format.TIME)
        ok2, end = self.player.query_duration(Gst.Format.TIME)
        if ok1 and ok2 and end > 0:
            self.seek.set_value(min(100, pos/end*100))
        return True

    def on_message(self, _, msg):
        if msg.type == Gst.MessageType.EOS:
            self.player.set_state(Gst.State.PAUSED)
            self.player.seek_simple(Gst.Format.TIME, Gst.SeekFlags.FLUSH, 0)
            self.playing = False
        elif msg.type == Gst.MessageType.ERROR:
            error, _ = msg.parse_error()
            self.status.set_text("Playback failed · " + str(error))
            self.player.set_state(Gst.State.NULL)
            self.playing = False

    def youtube(self, _):
        try:
            subprocess.Popen(["firefox-esr", "--new-window", "https://www.youtube.com/"])
        except OSError as error:
            self.message(error, True)

    def close(self, _):
        GLib.source_remove(self.timer)
        self.player.set_state(Gst.State.NULL)
