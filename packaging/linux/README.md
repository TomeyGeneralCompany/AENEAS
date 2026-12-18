# AENEAS Linux Wrapper (Debian / Ubuntu `.deb`, Portable `.tar.gz` / AppImage, Flatpak & systemd)

Native Linux desktop wrapper for **AENEAS — Automated Email Navigation, Extraction And Sorting** (`com.tomeygeneral.aeneas`) by Tomey General Company, LLC:

- Dedicated borderless desktop app window (automatically uses Chromium / Chrome / Brave / Edge `--app=` mode when installed, falling back cleanly to `xdg-open` / system browser)
- Single-instance desktop guard — clicking the launcher again focuses/reopens your inbox without starting duplicate daemons
- Standard XDG paths (`$XDG_DATA_HOME/aeneas` or `~/.local/share/aeneas`) with `0600` local secret permissions
- Full freedesktop `.desktop` entry, AppStream `metainfo.xml`, icon theme installation, and optional `systemd --user` background service
- Complete Gumroad hardware-bound license guard (`-UQskYLewFDnE5Sm17GsyA==`) built in

## Build Linux Packages

From the repository root:

```bash
./packaging/linux/build-linux.sh
```

This builds into `artifacts/`:
1. **`AENEAS-Linux-v1.0.0-<arch>.deb`** — Debian, Ubuntu, Mint, Pop!_OS, Zorin, Elementary installer (`sudo apt install ./artifacts/AENEAS-Linux-v1.0.0-amd64.deb`)
2. **`AENEAS-Linux-v1.0.0-<arch>.tar.gz`** — Universal portable Linux archive (extract anywhere and run `./aeneas-linux-launcher.sh`)
3. **`AENEAS-Linux-v1.0.0-<arch>.AppImage`** — Automatically produced whenever `appimagetool` is present in `PATH`

## Optional: Build Flatpak Package

```bash
flatpak-builder --user --install --force-clean build/flatpak packaging/linux/com.tomeygeneral.aeneas.yml
flatpak run com.tomeygeneral.aeneas
```

## Optional: Auto-Start Background Poller with systemd

After installing the `.deb`:

```bash
systemctl --user daemon-reload
systemctl --user enable --now aeneas.service
```
