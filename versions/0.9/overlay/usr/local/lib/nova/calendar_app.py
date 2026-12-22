import json
import os
from pathlib import Path
from tools_common import Base, Gtk, button, row

DATA = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "nova" / "calendar.json"


class Window(Base):
    def __init__(self):
        super().__init__("Nova Calendar", 540, 460)
        self.events = self.read_events()
        self.calendar = Gtk.Calendar()
        self.calendar.connect("day-selected", self.refresh)
        self.box.pack_start(self.calendar, False, False, 0)
        self.event_text = Gtk.Entry(placeholder_text="Add a note for this day")
        self.box.pack_start(self.event_text, False, False, 0)
        self.box.pack_start(button("Save day note", self.add_event), False, False, 0)
        self.listbox = Gtk.ListBox()
        scroll = Gtk.ScrolledWindow()
        scroll.set_min_content_height(90)
        scroll.add(self.listbox)
        self.box.pack_start(scroll, True, True, 0)
        self.refresh()

    def read_events(self):
        try:
            value = json.loads(DATA.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError):
            return {}

    def selected_date(self):
        year, month, day = self.calendar.get_date()
        return "%04d-%02d-%02d" % (year, month + 1, day)

    def refresh(self, *_):
        for child in self.listbox.get_children():
            self.listbox.remove(child)
        for item in self.events.get(self.selected_date(), []):
            self.listbox.add(Gtk.Label(label="• " + item, xalign=0))
        self.listbox.show_all()

    def add_event(self, _):
        note = self.event_text.get_text().strip()
        if not note:
            return
        self.events.setdefault(self.selected_date(), []).append(note[:300])
        DATA.parent.mkdir(parents=True, exist_ok=True)
        temporary = DATA.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.events, indent=2), encoding="utf-8")
        temporary.replace(DATA)
        self.event_text.set_text("")
        self.refresh()
