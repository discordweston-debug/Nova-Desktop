#!/bin/bash
set -euo pipefail
ROOTDIR="$(cd -- "$(dirname -- "$0")/.." && pwd)"
BASEISO="$(realpath "${1:?Pass the 0.2 base ISO path}")"
[[ $EUID == 0 ]] || { echo "Run as root."; exit 1; }
if [[ "${2:-}" != inside ]]; then
  exec unshare --mount --propagation private bash "$0" "$BASEISO" inside
fi
WORK="$ROOTDIR/build-work"
[[ ! -e "$WORK" ]] || { echo "Build directory already exists. Move it before starting."; exit 1; }
mkdir -p "$WORK"
xorriso -osirrox on -indev "$BASEISO" \
  -extract /live/filesystem.squashfs "$WORK/base.squashfs" \
  -extract /boot/grub/grub.cfg "$WORK/grub.cfg" \
  -extract /boot/grub/unicode.pf2 "$WORK/unicode.pf2" -end
unsquashfs -no-progress -d "$WORK/root" "$WORK/base.squashfs"
unsquashfs -no-progress -d "$WORK/engine-root" "$WORK/base.squashfs"
R="$WORK/root"
E="$WORK/engine-root"
cleanup_mounts() {
  for root in "$R" "$E"; do
    umount -R "$root/dev" 2>/dev/null || true
    umount "$root/proc" 2>/dev/null || true
    umount -R "$root/sys" 2>/dev/null || true
  done
}
trap cleanup_mounts EXIT
for root in "$R" "$E"; do
  mount --rbind /dev "$root/dev"; mount --make-rslave "$root/dev"
  mount -t proc proc "$root/proc"
  mount --rbind /sys "$root/sys"; mount --make-rslave "$root/sys"
  cp --remove-destination -L /etc/resolv.conf "$root/etc/resolv.conf"
  printf '#!/bin/sh\nexit 101\n' > "$root/usr/sbin/policy-rc.d"
  chmod 755 "$root/usr/sbin/policy-rc.d"
  chroot "$root" env DEBIAN_FRONTEND=noninteractive apt-get update
done
chroot "$E" env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends build-essential cmake
chroot "$R" env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  freedoom crispy-doom python3-cairo python3-gi-cairo gir1.2-gtksource-4 \
  gir1.2-gstreamer-1.0 gir1.2-gst-plugins-base-1.0 gstreamer1.0-plugins-base \
  gstreamer1.0-plugins-good gstreamer1.0-libav ristretto xarchiver pavucontrol evince \
  gstreamer1.0-pulseaudio gstreamer1.0-alsa pulseaudio gstreamer1.0-x gstreamer1.0-gtk3 gstreamer1.0-tools thunderbird foliate network-manager network-manager-gnome flatpak lightdm-gtk-greeter \
  calamares calamares-settings-debian grub-common grub-pc-bin grub-efi-amd64-bin efibootmgr dosfstools e2fsprogs btrfs-progs xfsprogs ntfs-3g qt5-image-formats-plugins librsvg2-bin sudo x11-xserver-utils
# Keep sudo explicitly selected so Calamares' later apt autoremove cannot
# remove the privilege tool while cleaning live-session packages.
chroot "$R" apt-mark manual sudo
chroot "$R" systemctl enable NetworkManager.service
curl -fL --retry 3 https://codeload.github.com/ggml-org/llama.cpp/tar.gz/refs/tags/b4514 -o "$WORK/llama.tar.gz"
curl -fL --retry 3 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf?download=true' -o "$WORK/model.gguf"
mkdir -p "$E/tmp/llama"
tar -xzf "$WORK/llama.tar.gz" --strip-components=1 -C "$E/tmp/llama"
chroot "$E" cmake -S /tmp/llama -B /tmp/llama/build -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=OFF -DGGML_AVX=OFF -DGGML_AVX2=OFF \
  -DGGML_FMA=OFF -DGGML_F16C=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_SERVER=ON
chroot "$E" cmake --build /tmp/llama/build --target llama-server -j 4
for version in 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1.0 1.2; do
  cp -R "$ROOTDIR/versions/$version/overlay/." "$R/"
done
chmod 755 "$R/usr/sbin/update-grub"
mkdir -p "$R/etc/calamares/branding/nova"
cp -Rn "$R/etc/calamares/branding/debian/." "$R/etc/calamares/branding/nova/"
cp "$ROOTDIR/versions/1.2/overlay/etc/calamares/branding/nova/branding.desc" "$R/etc/calamares/branding/nova/branding.desc"
cp "$ROOTDIR/versions/1.2/overlay/usr/share/nova/nova-mark.svg" "$R/etc/calamares/branding/nova/nova-mark.svg"
rsvg-convert -w 256 -h 256 -o "$R/etc/calamares/branding/nova/nova-mark.png" "$R/etc/calamares/branding/nova/nova-mark.svg"
sed -i 's/^branding: debian$/branding: nova/' "$R/etc/calamares/settings.conf"
sed -i '/^disable-cancel-during-exec:/a hide-back-and-next-during-exec: true' "$R/etc/calamares/settings.conf"
sed -i 's/Nova Desktop 1\.0/Nova Desktop 1.2/g; s/Nova Setup 1\.0/Nova Setup 1.2/g; s/Nova Weather 1\.0/Nova Weather 1.2/g; s/Nova Assist 1\.0/Nova Assist 1.2/g; s@NovaDesktop/1\.0@NovaDesktop/1.2@g' \
  "$R/usr/local/bin/nova-setup" "$R/usr/local/bin/nova-about" "$R/usr/local/bin/nova-assist" \
  "$R/usr/local/lib/nova/weather.py" "$R/usr/local/lib/nova/welcome_center.py"
rm -f "$R/etc/xdg/autostart/calamares-desktop-icon.desktop" \
  "$R/usr/share/applications/calamares-install-debian.desktop"
python3 - "$R/usr/share/sounds/Nova" <<'PY'
import math, os, struct, sys, wave
directory = sys.argv[1]
os.makedirs(directory, exist_ok=True)
rate = 22050
for name, notes in (("startup", (523.25, 659.25, 783.99)), ("notification", (659.25, 880.0))):
    frames = bytearray()
    duration = 0.16
    for frequency in notes:
        count = int(rate * duration)
        for i in range(count):
            t = i / rate
            envelope = min(1.0, t * 45) * max(0.0, (duration - t) * 8)
            sample = int(9500 * envelope * math.sin(2 * math.pi * frequency * t))
            frames.extend(struct.pack("<h", sample))
    with wave.open(os.path.join(directory, name + ".wav"), "wb") as output:
        output.setnchannels(1); output.setsampwidth(2); output.setframerate(rate); output.writeframes(frames)
PY
mkdir -p "$R/usr/local/lib/nova" "$R/usr/share/nova/models" "$R/usr/share/doc/nova"
cp "$E/tmp/llama/build/bin/llama-server" "$R/usr/local/lib/nova/llama-server"
cp "$WORK/model.gguf" "$R/usr/share/nova/models/qwen2.5-0.5b-instruct-q4_k_m.gguf"
cp "$E/tmp/llama/LICENSE" "$R/usr/share/doc/nova/llama-LICENSE"
cp "$R/usr/share/common-licenses/Apache-2.0" "$R/usr/share/doc/nova/Qwen-Apache-2.0"
find "$R/usr/local/bin" -maxdepth 1 -name 'nova-*' -exec chmod 755 {} +
chmod 755 "$R/usr/local/lib/nova/llama-server" "$R/usr/local/libexec/nova-package"
find "$R/etc/skel/Desktop" -name '*.desktop' -exec chmod 755 {} +
printf 'Nova Desktop 1.2\nNova Setup 1.2\nBased on Debian 13\n' > "$R/etc/nova-release"
chroot "$R" apt-get clean
rm -f "$R/usr/sbin/policy-rc.d"
: > "$R/var/log/apt/history.log"
cleanup_mounts
trap - EXIT
mksquashfs "$R" "$WORK/filesystem.squashfs" -noappend -no-progress -comp zstd -Xcompression-level 10 -processors 4
sed -i 's/Live system (amd64)/Nova Desktop 1.2 (live)/' "$WORK/grub.cfg"
xorriso -indev "$BASEISO" -outdev "$WORK/Nova-Desktop-1.2.img" -boot_image any replay -padding 0 -overwrite on \
  -map "$WORK/filesystem.squashfs" /live/filesystem.squashfs \
  -map "$WORK/grub.cfg" /boot/grub/grub.cfg \
  -map "$ROOTDIR/versions/0.3/grub/config.cfg" /boot/grub/config.cfg \
  -mkdir /boot/grub/fonts -- -map "$WORK/unicode.pf2" /boot/grub/fonts/unicode.pf2 \
  -map "$ROOTDIR/versions/0.3/grub" /boot/grub/nova -commit -end
python3 "$ROOTDIR/build/finalize.py" "$WORK/Nova-Desktop-1.2.img"
sha256sum "$WORK/Nova-Desktop-1.2.img"
