from pathlib import Path
from tools_common import Base, Gtk, button


class Window(Base):
    def __init__(self):
        super().__init__("Nova Update Log", 690, 500)
        self.tabs = Gtk.Notebook()
        self.views = {}
        for title in ("Nova releases", "Package history"):
            view = Gtk.TextView(editable=False, cursor_visible=False, monospace=True)
            view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            view.set_left_margin(12)
            view.set_top_margin(12)
            scroll = Gtk.ScrolledWindow()
            scroll.add(view)
            self.tabs.append_page(scroll, Gtk.Label(label=title))
            self.views[title] = view
        self.box.pack_start(self.tabs, True, True, 0)
        self.box.pack_start(button("Refresh log", self.refresh), False, False, 0)
        self.refresh()

    def refresh(self, *_):
        files = {"Nova releases":Path("/usr/share/nova/CHANGELOG.txt"),
                 "Package history":Path("/var/log/apt/history.log")}
        for title, path in files.items():
            try:
                text = path.read_text(errors="replace")
                if title == "Package history":
                    text = text[-100000:] or "No package changes recorded yet."
            except OSError:
                text = "No log is available yet."
            self.views[title].get_buffer().set_text(text)
