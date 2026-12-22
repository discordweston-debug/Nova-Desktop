import subprocess
from tools_common import Base, Gtk

ENTRIES = [("Compatibility Center", ["compatibility"]), ("Welcome Center", ["welcome"]),
    ("Mail", ["mail"]), ("Vault", ["vault"]), ("Reader", ["reader"]), ("Gallery", ["gallery"]), ("Sounds", ["sounds"]),
    ("Photos", ["photos"]), ("PDF", ["pdf"]), ("Voice", ["voice"]), ("Clock", ["clock"]),
    ("Calendar", ["calendar"]), ("Transfer", ["transfer"]),
    ("Backup", ["backup"]), ("Devices", ["devices"]), ("History", ["history"]), ("Clipboard", ["clipboard"]),
    ("Settings", ["/usr/local/bin/nova-settings"]), ("Nova Updates", ["/usr/local/bin/nova-github-updates"]),
    ("Appearance", ["/usr/local/bin/nova-setup"]), ("Nova Store", ["/usr/local/bin/nova-store"]),
    ("Nova Assist", ["/usr/local/bin/nova-assist"]), ("About Nova", ["/usr/local/bin/nova-about"]),
    ("Boot Manager", ["boot"]), ("Recovery", ["recovery"]), ("Update Manager", ["update-manager"]),
    ("User Profile", ["profile"]), ("Task Manager", ["tasks"]), ("Storage", ["storage"]),
    ("Network Status", ["network"]), ("Recorder", ["recorder"]), ("Video", ["video"]), ("Help", ["help"])
]

class Window(Base):
    def __init__(self):
        super().__init__("Nova Control Center", 640, 530)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for i, (name, command) in enumerate(ENTRIES):
            item = Gtk.Button(label=name)
            item.set_size_request(-1, 44)
            item.connect("clicked", self.open, command)
            grid.attach(item, i % 3, i // 3, 1, 1)
        scroll = Gtk.ScrolledWindow()
        scroll.add(grid)
        self.box.pack_start(scroll, True, True, 0)

    def open(self, _, command):
        try:
            subprocess.Popen(command if command[0].startswith("/") else ["/usr/local/bin/nova-tools", *command])
        except OSError as error:
            self.message(error, True)
