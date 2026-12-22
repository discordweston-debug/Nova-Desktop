from pathlib import Path
import subprocess
from tools_common import Base, Gtk

class Window(Base):
    def __init__(self):
        super().__init__('Nova Welcome Center', 700, 560)
        self.box.pack_start(Gtk.Label(label='Welcome to Nova Desktop 1.0', xalign=0), False, False, 4)
        self.box.pack_start(Gtk.Label(label='What’s new: Nova Setup 0.2, Compatibility Center, and a larger installable games catalog.', xalign=0), False, False, 6)
        self.box.pack_start(Gtk.Label(label='Useful tutorials', xalign=0), False, False, 4)
        for name, path in [('Setup and first steps', '/usr/share/nova/help/setup.md'), ('Nova Store and games', '/usr/share/nova/help/store.md'), ('Compatibility checks', '/usr/share/nova/help/compatibility.md')]:
            button = Gtk.Button(label=name)
            button.connect('clicked', self.show_doc, path)
            self.box.pack_start(button, False, False, 2)
        self.box.pack_start(Gtk.Label(label='Installed application shortcuts', xalign=0), False, False, 4)
        grid = Gtk.Grid(column_spacing=6, row_spacing=6)
        for i, (name, key) in enumerate([('Store','store'),('Files','files'),('Browser','browser'),('Mail','mail'),('Photos','photos'),('PDF','pdf'),('Voice','voice'),('Transfer','transfer'),('Compatibility','compatibility')]):
            button = Gtk.Button(label=name)
            button.connect('clicked', self.launch, key)
            grid.attach(button, i % 3, i // 3, 1, 1)
        self.box.pack_start(grid, False, False, 0)
        self.box.pack_start(Gtk.LinkButton(uri='https://github.com/discordweston-debug/Nova-Desktop/tree/main/versions/0.9/overlay/usr/share/nova/help', label='Nova documentation'), False, False, 4)
    def launch(self, _, key):
        commands = {'store':['/usr/local/bin/nova-store'], 'files':['thunar'], 'browser':['firefox-esr']}
        subprocess.Popen(commands.get(key, ['/usr/local/bin/nova-tools', key]))
    def show_doc(self, _, path):
        try:
            text = Path(path).read_text(encoding='utf-8')
        except OSError:
            text = 'This tutorial is not installed.'
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.INFO, buttons=Gtk.ButtonsType.CLOSE, text=text[:5000])
        dialog.run()
        dialog.destroy()
