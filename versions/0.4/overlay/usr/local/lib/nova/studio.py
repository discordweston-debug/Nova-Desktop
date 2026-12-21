import io
import cairo
from tools_common import Base, Gtk, Gdk, button, row


class Window(Base):
    def __init__(self):
        super().__init__("Nova Studio", 850, 650)
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 960, 600)
        self.undo = []
        self.clear_surface()
        self.last = None
        self.color = Gtk.ColorButton()
        rgba = Gdk.RGBA()
        rgba.parse("#315f54")
        self.color.set_rgba(rgba)
        self.width = Gtk.SpinButton.new_with_range(1, 60, 1)
        self.width.set_value(8)
        self.box.pack_start(row(button("Open PNG", self.open), button("Save PNG", self.save),
            button("Undo", self.restore), button("Clear", self.clear), self.color,
            Gtk.Label(label="Brush size"), self.width), False, False, 0)
        self.canvas = Gtk.DrawingArea()
        self.canvas.set_size_request(480, 300)
        self.canvas.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK |
                               Gdk.EventMask.POINTER_MOTION_MASK)
        self.canvas.connect("draw", self.draw)
        self.canvas.connect("button-press-event", self.press)
        self.canvas.connect("motion-notify-event", self.move)
        self.canvas.connect("button-release-event", self.release)
        self.box.pack_start(self.canvas, True, True, 0)
        self.box.pack_start(Gtk.Label(label="Draw on the canvas. Save your artwork as a PNG."),
                            False, False, 0)

    def clear_surface(self):
        ctx = cairo.Context(self.surface)
        ctx.set_source_rgb(1, 1, 1)
        ctx.paint()

    def snapshot(self):
        data = io.BytesIO()
        self.surface.write_to_png(data)
        self.undo.append(data.getvalue())
        self.undo = self.undo[-10:]

    def coords(self, event):
        return (event.x * 960 / max(1, self.canvas.get_allocated_width()),
                event.y * 600 / max(1, self.canvas.get_allocated_height()))

    def draw(self, _, ctx):
        ctx.scale(self.canvas.get_allocated_width()/960, self.canvas.get_allocated_height()/600)
        ctx.set_source_surface(self.surface)
        ctx.paint()

    def stroke(self, a, b):
        ctx = cairo.Context(self.surface)
        c = self.color.get_rgba()
        ctx.set_source_rgba(c.red, c.green, c.blue, c.alpha)
        ctx.set_line_width(self.width.get_value())
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(*a)
        ctx.line_to(b[0]+0.01, b[1]+0.01)
        ctx.stroke()
        self.canvas.queue_draw()

    def press(self, _, event):
        if event.button == 1:
            self.snapshot()
            self.last = self.coords(event)
            self.stroke(self.last, self.last)

    def move(self, _, event):
        if self.last:
            point = self.coords(event)
            self.stroke(self.last, point)
            self.last = point

    def release(self, _, event):
        self.last = None

    def restore(self, _):
        if self.undo:
            self.surface = cairo.ImageSurface.create_from_png(io.BytesIO(self.undo.pop()))
            self.canvas.queue_draw()

    def clear(self, _):
        self.snapshot()
        self.clear_surface()
        self.canvas.queue_draw()

    def open(self, _):
        path = self.file()
        if path:
            try:
                image = cairo.ImageSurface.create_from_png(path)
                self.snapshot()
                ctx = cairo.Context(self.surface)
                ctx.set_source_rgb(1, 1, 1)
                ctx.paint()
                ctx.scale(960/image.get_width(), 600/image.get_height())
                ctx.set_source_surface(image)
                ctx.paint()
                self.canvas.queue_draw()
            except Exception as error:
                self.message(error, True)

    def save(self, _):
        path = self.file(save=True, name="Nova artwork.png")
        if path:
            try:
                self.surface.write_to_png(path)
            except Exception as error:
                self.message(error, True)
