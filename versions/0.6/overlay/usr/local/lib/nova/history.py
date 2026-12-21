from tools_common import Base, Gtk, button, row
from local_data import read_list, write_list

class Window(Base):
    def __init__(self):
        super().__init__("Nova History", 620, 420)
        self.box.pack_start(Gtk.Label(label="Recent Nova tool launches on this device.", xalign=0), False, False, 0)
        self.view = Gtk.TextView(editable=False, monospace=True, cursor_visible=False)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Refresh", self.refresh), button("Clear history", self.clear)), False, False, 0)
        self.refresh()

    def refresh(self, *_):
        items = read_list("activity.json")
        lines = [str(x.get("time", "")) + "   " + str(x.get("app", "")) for x in items if isinstance(x, dict)]
        self.view.get_buffer().set_text("\n".join(lines) or "No recent launches.")

    def clear(self, _):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text="Clear Nova launch history?")
        result = dialog.run()
        dialog.destroy()
        if result == Gtk.ResponseType.OK:
            try:
                write_list("activity.json", [])
                self.refresh()
            except OSError as error:
                self.message(error, True)
