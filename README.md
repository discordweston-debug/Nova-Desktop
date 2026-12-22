# Nova Desktop

Nova Desktop is a Linux-based live desktop created by Weston Hyde with help from OpenAI Codex. It combines Debian 13, Xfce, a Nova application collection and a local AI assistant.

## Version 1.0 (full release)

Nova 1.0 includes an animated Nova login welcome, a first-run wizard, the XFCE taskbar, custom system tones, a larger Store with screenshot links and install progress, update and uninstall actions, and a refreshed Weather app with Fahrenheit, automatic approximate location, current/hourly/7-day forecasts, US alerts and a movable RainViewer radar. NetworkManager detects nearby Wi-Fi and reconnects to saved networks. Minecraft opens the official Linux launcher download page. Nova Store offers Sober from Flathub as an unofficial community Roblox client for x86-64 Linux; compatibility can change independently of Nova.

The project website is in `docs/` and is intended for GitHub Pages.

## Version 0.9 (testing)

Nova Setup 0.2 guides first boot through welcome, theme selection, display settings, user preferences and network setup. Nova Compatibility Center checks RAM, CPU architecture, storage, resolution, network and graphics/audio devices. Nova Welcome Center shows release notes, tutorials, app shortcuts and documentation. Nova Store now lists 61 curated Debian applications, including 26 games.

## Version 0.8

Nova Desktop 0.8 adds Nova Dark, Nova Light, Nova Classic and Nova Neon themes; Nova Photos, Nova PDF, Nova Voice, Nova Clock, Nova Calendar and Nova Transfer. The new tools appear in Nova Hub, Control Center, the application menu and Nova Assist.

## Version 0.7

- **Nova Mail** opens Thunderbird for email and composing messages.
- **Nova Vault** collects and exports local file copies. Files are not encrypted.
- **Nova Reader** opens text, PDF and EPUB documents.
- **Nova Gallery** shows picture thumbnails and previews.
- **Nova Sounds** lets you choose startup and Assist notification sounds.
- **Nova Store** offers 39 curated apps with categories, search, installed filtering, installation and removal.
- **Nova Assist** now finds the bundled Qwen 0.5B model correctly and falls back when a selected model is missing.

The new apps appear in Nova Hub, Control Center, the application menu and Nova Assist.

See [CHANGELOG.md](CHANGELOG.md) for earlier releases.

## What you need

- An x86-64 computer with compatible UEFI or legacy BIOS USB boot support.
- An 8 GB or larger USB stick. Writing the image erases the selected stick.
- A Windows computer with Rufus for writing the image, or an x86-64 virtual machine with UEFI and at least 4 GB RAM recommended.

ARM Chromebooks cannot run this image. Chromebook firmware and hardware vary. Physical Chromebook hardware was not tested for 0.8.

## Download and boot

Get the current 1.0 image, checksum and Rufus guide from the [Nova GitHub releases page](https://github.com/discordweston-debug/Nova-Desktop/releases). The project website links to the same current release information.

In PowerShell, in the folder containing the two parts, run

```powershell
$output = [IO.File]::Create("Nova-Desktop-1.0.img")
try {
    foreach ($part in "Nova-Desktop-1.0.img.part1", "Nova-Desktop-1.0.img.part2") {
        $input = [IO.File]::OpenRead((Join-Path (Get-Location) $part))
        try { $input.CopyTo($output) } finally { $input.Dispose() }
    }
} finally { $output.Dispose() }
Get-FileHash .\Nova-Desktop-1.0.img -Algorithm SHA256
```

Compare the hash with the release checksum. In Rufus select the reconstructed image and the correct USB stick. Choose raw/DD mode if prompted. Boot using your computer's compatible USB boot method.

For a VM, attach the reconstructed image as a raw disk or USB storage device. Live session changes normally disappear on restart. Save important files to a separate writable drive.

## Using Nova

Open Nova Control Center or Nova Hub. Try “open mail”, “open vault”, “open reader”, “open gallery” or “open sounds” in Nova Assist. The assistant uses a small local model and can make mistakes.

Backup skips symbolic links and leaves existing files alone. Clipboard capture is manual. History records Nova tool launches and excludes browser history. YouTube opens the official website and may show ads.

## Source and building

- `versions/` holds the source overlays and desktop assets for each release.
- `build/build.sh` builds a new image from the 0.2 base ISO and the overlays.
- `docs/` contains visual material.

The 0.2 base ISO is available from the [base release](https://github.com/discordweston-debug/Nova-Desktop/releases/tag/v0.2-base). Build on Linux or WSL with root access, internet, xorriso, squashfs-tools, curl and Python 3. See [build instructions](build/README.md).

For future versions, see the [release checklist](docs/RELEASING.md).

Debian, Xfce, llama.cpp, Qwen and other included components retain their respective licenses. Nova source licensing has not yet been selected.
