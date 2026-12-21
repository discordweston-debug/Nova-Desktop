#!/bin/bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")" && pwd)"
BUILD="$ROOT/nova-build"
if [ "$(id -u)" -ne 0 ]; then
  echo "Run with sudo on a Debian amd64 build machine." >&2
  exit 1
fi
if [ "$(uname -m)" != x86_64 ]; then
  echo "This build targets amd64. Use an amd64 Debian build machine." >&2
  exit 1
fi
command -v lb >/dev/null || { echo "Install live-build first." >&2; exit 1; }
if [ -e "$BUILD" ]; then
  echo "Build directory already exists: $BUILD" >&2
  echo "Move it aside before starting a fresh build." >&2
  exit 1
fi
mkdir -p "$BUILD"
cd "$BUILD"
lb config --distribution trixie --architectures amd64 \
  --binary-image iso-hybrid --debian-installer none --initramfs live-boot \
  --archive-areas "main contrib non-free-firmware" \
  --image-name nova-desktop-0.2 --iso-volume NOVA_02 \
  --iso-application "Nova Desktop 0.2" --iso-publisher "Nova Desktop" \
  --bootappend-live "boot=live components quiet"
mkdir -p config/includes.chroot config/package-lists
cp -R "$ROOT/overlay/." config/includes.chroot/
cp "$ROOT/nova.list.chroot" config/package-lists/nova.list.chroot
chmod 755 config/includes.chroot/usr/local/bin/nova-*
chmod 755 config/includes.chroot/etc/skel/Desktop/*.desktop
lb build
echo "Build finished. Look for nova-desktop-0.2*.iso in $BUILD"
