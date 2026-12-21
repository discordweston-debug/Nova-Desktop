import hashlib
from datetime import datetime
from tools_common import Base, Gtk, Gdk, button, row
from local_data import read_list, write_list

class Window(Base):
    def __init__(self):
        super().__init__("Nova Clipboard", 650, 440)
        self.clip = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        self.box.pack_start(Gtk.Label(label="Save text only when you choose Capture.", xalign=0), False, False, 0)
        self.store = Gtk.ListStore(str, str)
        self.view = Gtk.TreeView(model=self.store)
        self.view.append_column(Gtk.TreeViewColumn("Saved text", Gtk.CellRendererText(), text=0))
        self.selection = self.view.get_selection()
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.box.pack_start(scroll, True, True, 0)
        self.box.pack_start(row(button("Capture current text", self.capture), button("Copy selected", self.copy),
                                button("Remove selected", self.remove), button("Clear all", self.clear)), False, False, 0)
        self.refresh()

    def refresh(self):
        self.store.clear()
        for item in read_list("clipboard.json"):
            if isinstance(item, str):
                self.store.append((item.replace("\n", " ")[:120], item))

    def save(self, items):
        try:
            write_list("clipboard.json", items[:50])
            self.refresh()
        except OSError as error:
            self.message(error, True)

    def capture(self, _):
        text = self.clip.wait_for_text()
        if not text:
            self.message("The clipboard has no text.")
            return
        if len(text) > 100000:
            self.message("This text is too long to save.")
            return
        old = [x for x in read_list("clipboard.json") if isinstance(x, str) and x != text]
        self.save([text] + old)

    def selected(self):
        model, it = self.selection.get_selected()
        return model[it][1] if it else None

    def copy(self, _):
        value = self.selected()
        if value is not None:
            self.clip.set_text(value, -1)
            self.clip.store()

    def remove(self, _):
        value = self.selected()
        if value is not None:
            self.save([x for x in read_list("clipboard.json") if x != value])

    def clear(self, _):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL, text="Remove all saved clipboard text?")
        result = dialog.run()
        dialog.destroy()
        if result == Gtk.ResponseType.OK:
            self.save([])
