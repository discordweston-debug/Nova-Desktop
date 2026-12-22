# Building Nova Desktop 0.9

Download the 0.2 base ISO from the base release. On Debian or Ubuntu Linux, install xorriso, squashfs-tools, curl, Python 3 and standard build tools. WSL can be used with a Linux filesystem for the build directory.

Run as root from the repository directory

```bash
sudo bash build/build.sh /path/to/nova-desktop-0.2-amd64.hybrid.iso
```

The script creates `build-work/`, extracts the base filesystem, downloads the Qwen model and llama.cpp source, builds the local AI server, installs Debian packages in the build root, applies each Nova overlay and assembles a hybrid image. It needs internet access and substantial free disk space. The script leaves its build directory for inspection.

The 0.8 image was built from the 0.2 base ISO and the 0.8 overlay. A fresh build may use newer Debian package versions and may differ from the published release. Nova Voice uses the included GStreamer audio capture components and the active PulseAudio input.
