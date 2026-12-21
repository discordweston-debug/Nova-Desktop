from tools_common import Base, Gtk, Gdk, GLib, button, row


class Window(Base):
    def __init__(self):
        super().__init__("Nova Capture", 480, 250)
        self.box.pack_start(Gtk.Label(label="Capture the entire desktop as a PNG."), False, False, 0)
        self.delay = Gtk.ComboBoxText()
        for text in ("No delay", "3 seconds", "5 seconds"):
            self.delay.append_text(text)
        self.delay.set_active(0)
        self.box.pack_start(row(Gtk.Label(label="Delay"), self.delay), False, False, 0)
        self.box.pack_start(button("Capture desktop", self.capture), False, False, 0)
        self.preview = Gtk.Image()
        self.box.pack_start(self.preview, True, True, 0)
        self.pixbuf = None
        self.save = button("Save PNG", self.save_image)
        self.save.set_sensitive(False)
        self.box.pack_start(self.save, False, False, 0)

    def capture(self, _):
        delay = (0, 3, 5)[max(0, self.delay.get_active())]
        self.hide()
        Gdk.Display.get_default().sync()
        GLib.timeout_add(700 + delay*1000, self.take)

    def take(self):
        root = Gdk.get_default_root_window()
        try:
            self.pixbuf = Gdk.pixbuf_get_from_window(root, 0, 0, root.get_width(), root.get_height())
            if not self.pixbuf:
                raise RuntimeError("The desktop could not be captured.")
            scaled = self.pixbuf.scale_simple(320, max(1, int(320*self.pixbuf.get_height()/self.pixbuf.get_width())),
                                               2)
            self.preview.set_from_pixbuf(scaled)
            self.save.set_sensitive(True)
            self.show_all()
        except Exception as error:
            self.show_all()
            self.message(error, True)
        return False

    def save_image(self, _):
        path = self.file(save=True, name="Nova capture.png")
        if path and self.pixbuf:
            try:
                self.pixbuf.savev(path, "png", [], [])
            except Exception as error:
                self.message(error, True)
