import subprocess
from tools_common import Base, Gtk

SETTINGS = [
    ("All Settings", ["xfce4-settings-manager"]),
    ("Display", ["xfce4-display-settings"]),
    ("Appearance", ["xfce4-appearance-settings"]),
    ("Keyboard", ["xfce4-keyboard-settings"]),
    ("Sound", ["pavucontrol"]),
    ("Network", ["nm-connection-editor"]),
    ("Nova Setup", ["/usr/local/bin/nova-setup"]),
]

class Window(Base):
    def __init__(self):
        super().__init__("Nova Settings", 520, 410)
        intro = Gtk.Label(label="Choose a setting to open its control panel.")
        intro.set_xalign(0)
        self.box.pack_start(intro, False, False, 4)
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True)
        for index, (name, command) in enumerate(SETTINGS):
            item = Gtk.Button(label=name)
            item.set_size_request(180, 48)
            item.connect("clicked", self.open_setting, command)
            grid.attach(item, index % 2, index // 2, 1, 1)
        self.box.pack_start(grid, False, False, 8)

    def open_setting(self, _button, command):
        try:
            subprocess.Popen(command)
        except OSError as error:
            self.message("Could not open this settings panel: " + str(error), True)

window = Window()
window.connect("destroy", Gtk.main_quit)
window.show_all()
Gtk.main()
