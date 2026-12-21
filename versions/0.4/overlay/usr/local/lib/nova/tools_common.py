import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf


class Base(Gtk.Window):
    def __init__(self, title, width=650, height=470):
        super().__init__(title=title)
        self.set_default_size(width, height)
        self.set_border_width(14)
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(self.box)
        heading = Gtk.Label()
        heading.set_markup("<span size='x-large' weight='bold'>" + GLib.markup_escape_text(title) + "</span>")
        heading.set_xalign(0)
        self.box.pack_start(heading, False, False, 0)

    def message(self, text, error=False):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True,
            message_type=Gtk.MessageType.ERROR if error else Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK, text=str(text))
        dialog.run()
        dialog.destroy()

    def file(self, save=False, folder=False, multiple=False, name=None):
        action = Gtk.FileChooserAction.SELECT_FOLDER if folder else (
            Gtk.FileChooserAction.SAVE if save else Gtk.FileChooserAction.OPEN)
        dialog = Gtk.FileChooserDialog(title="Choose destination" if save or folder else "Open file",
            transient_for=self, action=action)
        dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Choose", Gtk.ResponseType.OK)
        if save:
            dialog.set_do_overwrite_confirmation(True)
        if name:
            dialog.set_current_name(name)
        if multiple:
            dialog.set_select_multiple(True)
        result = dialog.run()
        paths = dialog.get_filenames() if multiple else dialog.get_filename()
        dialog.destroy()
        return paths if result == Gtk.ResponseType.OK else ([] if multiple else None)


def button(label, callback):
    item = Gtk.Button(label=label)
    item.connect("clicked", callback)
    return item


def row(*items):
    box = Gtk.Box(spacing=8)
    for item in items:
        box.pack_start(item, False, False, 0)
    return box
