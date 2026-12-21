GROUPS = {
    "Office": [
        ("libreoffice-writer", "LibreOffice Writer", "Write documents"),
        ("libreoffice-calc", "LibreOffice Calc", "Edit spreadsheets"),
        ("libreoffice-impress", "LibreOffice Impress", "Make presentations"),
        ("libreoffice-draw", "LibreOffice Draw", "Draw diagrams"),
        ("thunderbird", "Thunderbird", "Read and send email"),
        ("evince", "Evince", "Read PDF documents"),
        ("foliate", "Foliate", "Read electronic books"),
        ("xournalpp", "Xournal++", "Take handwritten notes"),
    ],
    "Graphics": [
        ("gimp", "GIMP", "Edit images and photos"),
        ("inkscape", "Inkscape", "Create vector illustrations"),
        ("krita", "Krita", "Paint and draw"),
        ("pinta", "Pinta", "Draw and edit images"),
        ("drawing", "Drawing", "Create simple drawings"),
        ("ristretto", "Ristretto", "View images"),
        ("shotwell", "Shotwell", "Organize photos"),
        ("simple-scan", "Document Scanner", "Scan documents"),
        ("tuxpaint", "Tux Paint", "Draw colorful pictures"),
    ],
    "Media": [
        ("vlc", "VLC", "Play video and audio"),
        ("audacity", "Audacity", "Record and edit audio"),
        ("rhythmbox", "Rhythmbox", "Organize and play music"),
        ("celluloid", "Celluloid", "Play videos"),
        ("obs-studio", "OBS Studio", "Record your screen"),
        ("kdenlive", "Kdenlive", "Edit videos"),
    ],
    "Development": [
        ("geany", "Geany", "Edit source files"),
        ("idle", "IDLE", "Edit and run Python programs"),
        ("meld", "Meld", "Compare files and folders"),
        ("mousepad", "Mousepad", "Edit plain text"),
    ],
    "Utilities": [
        ("xarchiver", "Xarchiver", "Manage archives"),
        ("pavucontrol", "Volume Control", "Adjust audio volume"),
        ("gnome-calculator", "Calculator", "Calculate numbers"),
        ("gnome-calendar", "Calendar", "Plan events"),
        ("gnome-clocks", "Clocks", "View clocks and timers"),
        ("baobab", "Disk Usage Analyzer", "Explore disk usage"),
        ("gnome-font-viewer", "Font Viewer", "Preview fonts"),
        ("xfce4-screenshooter", "Screenshooter", "Capture screenshots"),
    ],
    "Games": [
        ("gnome-chess", "GNOME Chess", "Play a game of chess"),
        ("supertux", "SuperTux", "Play a platform game"),
        ("neverball", "Neverball", "Play a rolling ball game"),
        ("gnome-mines", "Mines", "Play a puzzle game"),
    ],
}
CATALOG = {package: (name, description, "applications-other")
           for group in GROUPS.values() for package, name, description in group}
GROUP = {package: category for category, group in GROUPS.items() for package, _, _ in group}
