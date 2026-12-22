import subprocess
from tools_common import Base, Gtk

TOOLS = [("compatibility","Compatibility Center"), ("welcome","Welcome Center"), ("mail","Mail"), ("vault","Vault"), ("reader","Reader"), ("gallery","Gallery"), ("sounds","Sounds"),
         ("photos","Photos"), ("pdf","PDF"), ("voice","Voice"), ("clock","Clock"),
         ("calendar","Calendar"), ("transfer","Transfer"),
         ("backup","Backup"), ("devices","Devices"), ("history","History"), ("clipboard","Clipboard"),
         ("control","Control Center"), ("tasks","Task Manager"), ("video","Video"),
         ("boot","Boot Manager"), ("recovery","Recovery"), ("update-manager","Update Manager"),
         ("profile","User Profile"), ("storage","Storage"), ("network","Network Status"),
         ("recorder","Recorder"), ("help","Help"), ("monitor","System Monitor"), ("studio","Studio"), ("music","Music"),
         ("weather","Weather"), ("capture","Capture"), ("archive","Archive"),
         ("code","Code"), ("updates","Update Log"), ("doom","Doom")]


class Window(Base):
    def __init__(self):
        super().__init__("Nova Hub", 620, 460)
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True, row_homogeneous=True)
        for i, (key, name) in enumerate(TOOLS):
            item = Gtk.Button()
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            icon = Gtk.Image.new_from_file("/usr/share/nova/icons/" + key + ".svg")
            box.pack_start(icon, True, True, 0)
            box.pack_start(Gtk.Label(label=name), False, False, 0)
            item.add(box)
            item.connect("clicked", self.open, key)
            grid.attach(item, i % 3, i // 3, 1, 1)
        scroll = Gtk.ScrolledWindow()
        scroll.add(grid)
        self.box.pack_start(scroll, True, True, 0)

    def open(self, _, key):
        command = ["/usr/local/bin/nova-doom"] if key == "doom" else ["/usr/local/bin/nova-tools", key]
        try:
            subprocess.Popen(command)
        except OSError as error:
            self.message(error, True)
