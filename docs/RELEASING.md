# Release checklist

1. Copy the previous overlay into a new version directory and add the changes. Keep earlier version directories for reference.
2. Update the Nova version in the startup and About screens, `/etc/nova-release`, and the boot menu label.
3. Add a dated entry to `CHANGELOG.md` describing new apps, changes, and known limits.
4. Update the build script to apply the new overlay. Build and test the image in an x86-64 UEFI USB virtual machine.
5. Split the image with `python3 build/split-image.py path/to/Nova-Desktop-VERSION.img output-directory`.
6. Commit the source and changelog. Create a GitHub release for the version and attach all image parts, the SHA256 file and the installation guide.
7. Verify the release assets and update the README download link.

Keep personal files and credentials out of the repository. Live sessions normally lose changes after restarting.
