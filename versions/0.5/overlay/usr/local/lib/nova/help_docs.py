from tools_common import Base, Gtk, button, row
from help_search import search
from pathlib import Path

class Window(Base):
    def __init__(self):
        super().__init__("Nova Help", 650, 480)
        self.query = Gtk.Entry(placeholder_text="Search local help")
        self.query.connect("activate", self.find)
        self.box.pack_start(row(self.query, button("Search", self.find)), False, False, 0)
        self.view = Gtk.TextView(editable=False, cursor_visible=False)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.view.get_buffer().set_text("Search Nova help documents for a topic.")

    def find(self, _):
        result = search(self.query.get_text())
        text = "\n\n".join(title + "\n\n" + doc for _,title,doc in result)
        self.view.get_buffer().set_text(text or "No matching help documents.")
