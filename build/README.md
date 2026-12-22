# Building Nova Desktop 1.2

Download the 0.2 base ISO from the base release. On Debian or Ubuntu Linux, install xorriso, squashfs-tools, curl, Python 3 and standard build tools. WSL can be used with a Linux filesystem for the build directory.

Run as root from the repository directory

```bash
sudo bash build/build.sh /path/to/nova-desktop-0.2-amd64.hybrid.iso
```

The script creates `build-work/`, extracts the base filesystem, downloads the Qwen model and llama.cpp source, builds the local AI server, installs Debian packages in the build root, applies each Nova overlay and assembles a hybrid image. It includes Debian's Calamares settings, partition tools, BIOS/UEFI GRUB tools and the EFI boot manager. Nova Setup launches Debian's live-media installer wrapper with Nova branding. It needs internet access and substantial free disk space. The script leaves its build directory for inspection.

The 1.2 image is built from the 0.2 base ISO and overlays 0.3 through 1.2. A fresh build may use newer Debian package versions and may differ from the published release. Nova Voice uses the included GStreamer audio capture components and the active PulseAudio input. Nova Weather uses Open-Meteo, RainViewer, the US National Weather Service and IP geolocation services.
