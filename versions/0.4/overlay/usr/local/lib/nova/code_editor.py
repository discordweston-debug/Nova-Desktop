from pathlib import Path
from tools_common import Base, Gtk, Gdk, button, row
import gi
gi.require_version("GtkSource", "4")
from gi.repository import GtkSource


class Window(Base):
    def __init__(self):
        super().__init__("Nova Code", 850, 620)
        self.path = None
        self.buffer = GtkSource.Buffer()
        self.buffer.set_highlight_syntax(True)
        self.buffer.set_highlight_matching_brackets(True)
        self.view = GtkSource.View.new_with_buffer(self.buffer)
        self.view.set_show_line_numbers(True)
        self.view.set_auto_indent(True)
        self.view.set_tab_width(4)
        self.view.set_monospace(True)
        self.box.pack_start(row(button("New", self.new), button("Open", self.open),
            button("Save", self.save), button("Save as", self.save_as), button("Find", self.find)),
            False, False, 0)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.status = Gtk.Label(label="Untitled")
        self.status.set_xalign(0)
        self.box.pack_start(self.status, False, False, 0)
        self.connect("key-press-event", self.key)
        self.connect("delete-event", self.closing)

    def language(self):
        manager = GtkSource.LanguageManager.get_default()
        language = manager.guess_language(self.path, None) if self.path else None
        self.buffer.set_language(language)

    def discard(self):
        if not self.buffer.get_modified():
            return True
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                   buttons=Gtk.ButtonsType.NONE, text="Save changes first?")
        dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Discard", Gtk.ResponseType.NO,
                           "Save", Gtk.ResponseType.YES)
        result = dialog.run()
        dialog.destroy()
        return self.write() if result == Gtk.ResponseType.YES else result == Gtk.ResponseType.NO

    def new(self, _):
        if self.discard():
            self.path = None
            self.buffer.set_text("")
            self.buffer.set_modified(False)
            self.language()
            self.status.set_text("Untitled")

    def open(self, _):
        if not self.discard():
            return
        path = self.file()
        if path:
            try:
                text = Path(path).read_text(encoding="utf-8")
                self.path = path
                self.buffer.set_text(text)
                self.buffer.set_modified(False)
                self.language()
                self.status.set_text(path)
            except (OSError, UnicodeError) as error:
                self.message(error, True)

    def write(self, new_path=False):
        path = self.file(save=True, name=Path(self.path).name if self.path else "untitled.txt") if new_path or not self.path else self.path
        if not path:
            return False
        try:
            text = self.buffer.get_text(self.buffer.get_start_iter(), self.buffer.get_end_iter(), True)
            Path(path).write_text(text, encoding="utf-8")
            self.path = path
            self.buffer.set_modified(False)
            self.language()
            self.status.set_text(path)
            return True
        except OSError as error:
            self.message(error, True)
            return False

    def save(self, _):
        self.write()

    def save_as(self, _):
        self.write(True)

    def find(self, _):
        dialog = Gtk.Dialog(title="Find text", transient_for=self, modal=True)
        dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Find", Gtk.ResponseType.OK)
        entry = Gtk.Entry()
        dialog.get_content_area().pack_start(entry, True, True, 8)
        dialog.show_all()
        result = dialog.run()
        query = entry.get_text()
        dialog.destroy()
        if result == Gtk.ResponseType.OK and query:
            found = self.buffer.get_start_iter().forward_search(query, Gtk.TextSearchFlags.CASE_INSENSITIVE, None)
            if found:
                self.buffer.select_range(found[0], found[1])
                self.view.scroll_to_iter(found[0], .1, False, 0, 0)
            else:
                self.message("Text not found.")

    def key(self, _, event):
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            key = Gdk.keyval_name(event.keyval).lower()
            action = {"s":self.save, "o":self.open, "n":self.new, "f":self.find}.get(key)
            if action:
                action(None)
                return True
        return False

    def closing(self, *_):
        return not self.discard()
