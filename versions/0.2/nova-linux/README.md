# Nova Desktop 0.2

A Debian 13 based live-system build project for amd64. The desktop uses
Xfce, with Nova wallpapers, launchers, a startup screen and a setup app.
Firefox ESR is included as the browser.

## Included

- Browser, Terminal, Files, Notes and Nova Assist desktop shortcuts
- Nova Setup with Dunes, Fjord and Ember appearance choices
- A startup screen that can be shown or hidden at login
- Calamares system installer in the live session
- Nova Assist for local calculations, time, dates, notes and app launching

Nova Assist uses local command rules. Try `help`, `calculate 12 + 34`,
`remember buy milk`, `notes` or `open browser`.

## Build the ISO

Use an amd64 Debian 13 machine or virtual machine with internet access and
free disk space for the build. Install the build tools:

    sudo apt-get update
    sudo apt-get install live-build debootstrap squashfs-tools xorriso isolinux syslinux syslinux-common grub-efi-amd64-bin mtools dosfstools

Extract this project, open a terminal in its directory and run:

    sudo bash build.sh

The build creates a new `nova-build` directory. Look there for the
`nova-desktop-0.2*.iso` file. The script stops if that directory already
exists. Move an earlier build aside before starting another.

The build downloads Debian packages. The resulting image has not been
boot-tested in this environment. Test it in a virtual machine before using
the installer on a physical computer.

## Start and install

Boot the ISO in a virtual machine to try the desktop. Nova Setup opens at
login and offers appearance options and, during a live session, the system
installer. Calamares lets you select the installation destination.
Installing to a disk can erase its contents. Back up important files first.

The live session does not retain changes after shutdown. An installed system
stores your settings and notes on its selected disk.

## Project layout

- `build.sh` configures and runs Debian live-build
- `nova.list.chroot` lists packages in the image
- `overlay/` contains Nova applications, launchers and wallpapers
- `generate-wallpapers.js` regenerates the included SVG artwork with Node.js

The installer and base system use Debian components. Calamares may display
Debian branding during installation.
