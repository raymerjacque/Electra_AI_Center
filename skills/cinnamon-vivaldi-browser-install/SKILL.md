---
name: cinnamon-vivaldi-browser-install
description: Install, launch-verify and troubleshoot the Vivaldi browser (and other Chromium-based browsers) on MakuluLinux AI-OS via Flatpak/Snap/APT, including the freedesktop secret-keyring "Get(Label) failed" error and sandbox permission fixes.
triggers: ["install vivaldi", "vivaldi browser not opening", "Get(Label) failed freedesktop_secret_key_provider", "install chrome brave edge chromium browser flatpak", "set vivaldi as default browser cinnamon"]
---

# Vivaldi / Chromium Browser Install & Launch Verification (Cinnamon)

## Overview
Use this skill when the user asks to install **Vivaldi** (or another Chromium-based browser such as Brave, Vivaldi Snapshot, Chrome, Edge, Chromium) on MakuluLinux AI-OS, or when a Chromium browser installs but **fails to open a window** or logs:

```
ERROR:chromium/components/os_crypt/async/browser/freedesktop_secret_key_provider.cc:315] Get(Label) failed.
```

The install itself is one command; the value of this skill is the **launch verification loop** (process check → screenshot → log grep) and the **keyring / sandbox troubleshooting** that Chromium browsers need on a system with no Secret Service provider running.

## Proven Procedure

### 1. Check every source first (never double-install)
```bash
flatpak list | grep -i vivaldi
snap list  | grep -i vivaldi
dpkg -l    | grep -i vivaldi
```
If found in any source → report it and stop.

### 2. Install — Flatpak first (session preference, 1.6 TB free)
```bash
flatpak search vivaldi
flatpak install -y flathub com.vivaldi.Vivaldi
flatpak list | grep -i vivaldi          # verify
```
> First Flatpak install pulls `org.freedesktop.Platform` (~1–2 GB). Warn the user before it starts; it is a one-time cost.

**Fallbacks (only if Flatpak fails):**
```bash
snap find vivaldi && snap install vivaldi          # Snap Store
apt-cache search vivaldi                            # usually NOT in Debian repos
```
Web fallback (official Vivaldi `.deb` / repo) requires **explicit user confirmation** before adding any repository or downloading a `.deb`:
```bash
# ONLY after user confirms:
wget https://repo.vivaldi.com/archive/vivaldi-stable_<ver>_amd64.deb
sudo apt install -y ./vivaldi-stable_*.deb
```

### 3. Grant the sandbox the permissions browsers actually need
```bash
flatpak override --user --filesystem=xdg-download com.vivaldi.Vivaldi
flatpak override --user --filesystem=xdg-documents com.vivaldi.Vivaldi
```

### 4. Launch + verify (three-stage check)
```bash
flatpak run com.vivaldi.Vivaldi --enable-features=WebRTCPipeWireCapturer >/tmp/vivaldi.log 2>&1 &
sleep 6
pgrep -af vivaldi | head            # stage 1: process alive?
grep -iE "error|fail" /tmp/vivaldi.log | head   # stage 2: log clean?
```
Stage 3: take a desktop screenshot and confirm a browser window is actually mapped (a live process alone does **not** prove the UI opened — Chromium can start a zygote/GPU process and exit the window).

### 5. Fix the keyring error (`Get(Label) failed`)
This is emitted when no Secret Service provider is reachable, so Vivaldi cannot store passwords/cookies. It is **non-fatal** but must be resolved for a usable browser.

Option A — start a Secret Service provider (recommended):
```bash
sudo apt install -y gnome-keyring
eval "$(gnome-keyring-daemon --start --components=secrets,ssh --foreground)"
# or enable KeePassXC → Settings → Integrate with Secret Service API
```

Option B — bypass the OS keyring for the browser:
```bash
flatpak run com.vivaldi.Vivaldi --password-store=basic
```
Persist it by editing the Flatpak launcher args or adding a `~/.local/share/applications/com.vivaldi.Vivaldi.desktop` override with `Exec=flatpak run com.vivaldi.Vivaldi --password-store=basic`.

### 6. Make it the default browser (Cinnamon)
```bash
xdg-settings set default-web-browser com.vivaldi.Vivaldi.desktop
xdg-settings get default-web-browser
```

### 7. Remove / repair
```bash
flatpak remove -y com.vivaldi.Vivaldi
flatpak repair && flatpak update && flatpak reinstall -y com.vivaldi.Vivaldi
sudo apt autoremove -y
```

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Get(Label) failed` in log | No Secret Service / keyring daemon running | Step 5 (gnome-keyring or `--password-store=basic`) |
| Process exists but **no window** on screenshot | Chromium zygote/GPU process only; window crashed | Kill leftovers `pkill -f vivaldi`, relaunch with `--disable-gpu` to test, then re-enable |
| `bwrap: ... Operation not permitted` | bubblewrap missing or unprivileged userns disabled | `sudo apt install -y bubblewrap`; check `sysctl kernel.unprivileged_userns_clone=1` |
| Downloads silently fail inside browser | Flatpak sandbox lacks xdg-download | `flatpak override --user --filesystem=xdg-download com.vivaldi.Vivaldi` |
| Installed but no menu entry | Flatpak desktop file not exported | `flatpak repair --user`, then log out/in or `killall -9 nemo cinnamon` |
| Ran `sudo flatpak install ...` | Installs to system, wrong profile/permissions | Use plain `flatpak install` (user) unless system-wide is required |
| Browser opens blank after root run | Profile owned by root | `sudo chown -R $USER:$USER ~/.var/app/com.vivaldi.Vivaldi` |

**Never** run the browser as root, and never add the Vivaldi APT repo or download a `.deb` without showing the user the source and getting confirmation.
