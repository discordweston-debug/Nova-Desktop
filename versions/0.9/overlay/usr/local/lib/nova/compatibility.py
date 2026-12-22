import os
import platform
import re
import shutil
import subprocess
from tools_common import Base, Gtk

def inspect():
    try:
        ram = int(next(x for x in open('/proc/meminfo') if x.startswith('MemTotal:')).split()[1]) // 1024
    except Exception:
        ram = 0
    arch = platform.machine()
    free = shutil.disk_usage('/').free // (1024 ** 3)
    try:
        out = subprocess.run(['xrandr', '--current'], capture_output=True, text=True, timeout=4).stdout
        m = re.search(r'current (\d+) x (\d+)', out)
        resolution = f'{m.group(1)} × {m.group(2)}' if m else 'Not reported'
        display_ok = bool(m and int(m.group(1)) >= 1024 and int(m.group(2)) >= 600)
    except Exception:
        resolution, display_ok = 'Unavailable', False
    try:
        net = subprocess.run(['nmcli', '-t', '-f', 'STATE', 'general', 'status'], capture_output=True, text=True, timeout=4).stdout.strip()
        network_ok = 'connected' in net.lower()
    except Exception:
        net, network_ok = 'NetworkManager unavailable', False
    gfx = os.path.isdir('/sys/class/drm') and len(os.listdir('/sys/class/drm')) > 1
    audio = os.path.exists('/dev/snd')
    return [('Available RAM', ram >= 2048, f'{ram} MiB; 2 GiB recommended'),
            ('CPU compatibility', arch in ('x86_64', 'amd64'), f'{arch}; Nova image requires x86-64'),
            ('Storage', free >= 8, f'{free} GiB free; 8 GiB recommended'),
            ('Display resolution', display_ok, f'{resolution}; 1024 × 600 recommended'),
            ('Network availability', network_ok, net or 'NetworkManager unavailable'),
            ('Hardware support', gfx or audio, f'Graphics: {"detected" if gfx else "not reported"}; audio: {"detected" if audio else "not detected"}')]

class Window(Base):
    def __init__(self):
        super().__init__('Nova Compatibility Center', 680, 500)
        self.box.pack_start(Gtk.Label(label='Checks your current system against Nova recommendations.', xalign=0), False, False, 8)
        self.listbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.box.pack_start(self.listbox, True, True, 0)
        button = Gtk.Button(label='Run checks again')
        button.connect('clicked', lambda *_: self.refresh())
        self.box.pack_start(button, False, False, 8)
        self.refresh()
    def refresh(self):
        for child in self.listbox.get_children():
            self.listbox.remove(child)
        for title, ok, detail in inspect():
            row = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            row.pack_start(Gtk.Label(label=('PASS  ' if ok else 'CHECK  ') + title, xalign=0), False, False, 0)
            row.pack_start(Gtk.Label(label=detail, xalign=0), False, False, 0)
            self.listbox.pack_start(row, False, False, 3)
        self.listbox.show_all()
