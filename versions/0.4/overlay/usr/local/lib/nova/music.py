import os
from tools_common import Base, Gtk, GLib, button, row
import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst
Gst.init(None)


class Window(Base):
    def __init__(self):
        super().__init__("Nova Music", 620, 480)
        self.player = Gst.ElementFactory.make("playbin", "nova-player")
        if not self.player:
            raise RuntimeError("GStreamer playback is unavailable")
        self.paths = []
        self.index = -1
        self.playing = False
        self.dragging = False
        self.status = Gtk.Label(label="Choose audio files to begin.")
        self.status.set_xalign(0)
        self.box.pack_start(self.status, False, False, 0)
        self.box.pack_start(row(button("Add files", self.add_files), button("Previous", self.previous),
            button("Play / Pause", self.toggle), button("Next", self.next)), False, False, 0)
        self.seek = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.seek.set_draw_value(False)
        self.seek.connect("button-press-event", self.seek_start)
        self.seek.connect("button-release-event", self.seek_end)
        self.box.pack_start(self.seek, False, False, 0)
        self.list = Gtk.ListBox()
        self.list.connect("row-activated", self.activate)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.list)
        self.box.pack_start(scroll, True, True, 0)
        volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 1, .05)
        volume.set_value(.7)
        volume.set_digits(2)
        self.player.set_property("volume", .7)
        volume.connect("value-changed", lambda s: self.player.set_property("volume", s.get_value()))
        self.box.pack_start(row(Gtk.Label(label="Volume")), False, False, 0)
        self.box.pack_start(volume, False, False, 0)
        bus = self.player.get_bus()
        bus.add_signal_watch()
        bus.connect("message", self.message_bus)
        self.timer = GLib.timeout_add_seconds(1, self.tick)
        self.connect("destroy", self.close)

    def add_files(self, _):
        for path in self.file(multiple=True):
            if path in self.paths:
                continue
            self.paths.append(path)
            item = Gtk.ListBoxRow()
            label = Gtk.Label(label=os.path.basename(path))
            label.set_xalign(0)
            label.set_margin_start(8)
            label.set_margin_top(6)
            label.set_margin_bottom(6)
            item.add(label)
            self.list.add(item)
        self.list.show_all()

    def play(self, index):
        if not self.paths:
            return
        self.index = index % len(self.paths)
        self.player.set_state(Gst.State.NULL)
        self.player.set_property("uri", Gst.filename_to_uri(self.paths[self.index]))
        self.player.set_state(Gst.State.PLAYING)
        self.playing = True
        self.status.set_text("Playing · " + os.path.basename(self.paths[self.index]))
        self.list.select_row(self.list.get_row_at_index(self.index))

    def activate(self, _, item):
        self.play(item.get_index())

    def toggle(self, _):
        if self.index < 0:
            self.play(0)
        else:
            self.playing = not self.playing
            self.player.set_state(Gst.State.PLAYING if self.playing else Gst.State.PAUSED)
            self.status.set_text(("Playing · " if self.playing else "Paused · ") + os.path.basename(self.paths[self.index]))

    def previous(self, _):
        self.play(self.index - 1)

    def next(self, _):
        self.play(self.index + 1)

    def seek_start(self, _, event):
        self.dragging = True

    def seek_end(self, _, event):
        ok, duration = self.player.query_duration(Gst.Format.TIME)
        if ok:
            self.player.seek_simple(Gst.Format.TIME, Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT,
                                    int(duration * self.seek.get_value()/100))
        self.dragging = False

    def tick(self):
        if self.playing and not self.dragging:
            ok1, pos = self.player.query_position(Gst.Format.TIME)
            ok2, end = self.player.query_duration(Gst.Format.TIME)
            if ok1 and ok2 and end > 0:
                self.seek.set_value(min(100, pos/end*100))
        return True

    def message_bus(self, _, msg):
        if msg.type == Gst.MessageType.EOS:
            self.next(None)
        elif msg.type == Gst.MessageType.ERROR:
            error, _ = msg.parse_error()
            self.playing = False
            self.player.set_state(Gst.State.NULL)
            self.status.set_text("Playback failed · " + str(error))

    def close(self, _):
        GLib.source_remove(self.timer)
        self.player.set_state(Gst.State.NULL)
