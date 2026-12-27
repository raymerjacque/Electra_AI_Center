---
name: cinnamon-desklet-widget-troubleshooting
description: Use when a user asks about a "widget" on a Cinnamon desktop (desklet, applet or extension) — locating it on disk, checking what is actually enabled, reading its metadata, restarting Cinnamon and reading its logs to diagnose missing/broken desktop widgets.
triggers: ["es el widget nuevo del escritorio", "el desklet no aparece en el escritorio", "cinnamon desklet not showing", "widget de escritorio cinnamon", "enabled-desklets", "cinnamon applet o extension rota", "mi widget se come el panel"]
---

# Cinnamon Desklet / Widget Troubleshooting

## Overview
On Cinnamon, "widget del escritorio" almost always means a **desklet** (drawn on the desktop background), but users also call **panel applets** and **extensions** "widgets". This skill gives the exact paths, dconf/gsettings keys and log sources needed to (a) find the widget on disk, (b) confirm whether Cinnamon has it enabled, (c) inspect its `metadata.json`, and (d) read the real error when it fails to render or crashes the desktop.

Invoke when the user says something like *"es el widget nuevo del escritorio"*, *"no veo el desklet"*, *"el widget me ha roto el panel"*, or asks what desktop widgets are installed/active.

## Proven Procedure

### 0. Confirm the desktop is really Cinnamon
```bash
echo "$XDG_CURRENT_DESKTOP $DESKTOP_SESSION"
cinnamon --version 2>/dev/null || echo "cinnamon not installed"
```
If it is not Cinnamon, stop and switch to the matching DE skill (e.g. `mate-`, `xfce-`, `kde-`).

### 1. Locate every widget on disk (user + system)
```bash
# Desklets (desktop widgets)
ls -la ~/.local/share/cinnamon/desklets/ 2>/dev/null
ls -la /usr/share/cinnamon/desklets/ /usr/local/share/cinnamon/desklets/ 2>/dev/null

# Panel applets
ls -la ~/.local/share/cinnamon/applets/ 2>/dev/null
ls -la /usr/share/cinnamon/applets/ 2>/dev/null

# Extensions
ls -la ~/.local/share/cinnamon/extensions/ 2>/dev/null
ls -la /usr/share/cinnamon/extensions/ 2>/dev/null
```
Note the naming rules:
- Desklet folder name **must equal** the `uuid` in its `metadata.json`.
- Applet/extension folders are usually `<uuid>@<username>` (e.g. `weather@ghost1372`).

### 2. See what Cinnamon actually has enabled
```bash
gsettings get org.cinnamon enabled-desklets
gsettings get org.cinnamon enabled-applets
gsettings get org.cinnamon enabled-extensions
```
A desklet that exists on disk but is **not** in `enabled-desklets` will never be drawn. Enable it with:
```bash
gsettings set org.cinnamon enabled-desklets "['<uuid>@<user>']"
# or append to the existing list:
gsettings set org.cinnamon enabled-desklets "['$(gsettings get org.cinnamon enabled-desklets | tr -d "[]'" | sed "s/, *$/,/")'<uuid>@<user>']"
```

### 3. Inspect the widget's identity and requirements
```bash
D=~/.local/share/cinnamon/desklets/<uuid>
cat "$D/metadata.json"
ls -la "$D"
```
Key fields: `uuid`, `name`, `description`, `version`, `max-instances`, `cs_version` (must be compatible with the installed Cinnamon major version — a 5.x desklet on Cinnamon 6.x often renders blank).

### 4. Read the real error
```bash
grep -iE "cinnam|desklet|applet|error|exception" ~/.xsession-errors | tail -n 60
# or watch live while restarting:
cinnamon --replace 2>&1 | tee /tmp/cinnamon-replace.log
```
Common signatures:
- `Error: Could not find file ... desklet.js` → wrong folder/uuid name.
- `js_file_get_contents: error opening ...` → missing asset (image/css).
- `TypeError: ... is not a function` → desklet built for another Cinnamon API version.

### 5. Restart Cinnamon safely
```bash
# X11 session — detach so the restart does not kill your shell
setsid cinnamon --replace >/dev/null 2>&1 < /dev/null &
```
Keyboard equivalent: **Ctrl+Alt+Esc** restarts Cinnamon in place.
On Wayland sessions `cinnamon --replace` is unreliable — log out/in instead.

### 6. Per-desklet settings and cleanup
```bash
# dconf tree for desklet/applet config
dconf dump /org/cinnamon/desklets/ 2>/dev/null
dconf dump /org/cinnamon/applets/ 2>/dev/null

# Remove a broken desklet completely
rm -rf ~/.local/share/cinnamon/desklets/<uuid>
gsettings reset org.cinnamon enabled-desklets
dconf reset -f /org/cinnamon/desklets/<uuid>/ 2>/dev/null
```

### 7. If nothing is installed yet
```bash
apt search cinnamon-spices   # cinnamon-spices-desklets / -applets / -extensions
```
Then re-open *Desklets* (right-click desktop → **Add desklets…**) or ` cinnamon-settings desklets `.

## Pitfalls & Troubleshooting
- **User says "widget" but it is not a desklet.** Verify before assuming: panel items are applets, top-bar/tile/overview changes are extensions, and icons on the desktop are Nemo/Caja desktop icons — completely different subsystems.
- **`gsettings` returns `@as []`.** That means nothing is enabled; the widget exists on disk only.
- **Folder renamed but uuid not updated.** Cinnamon silently skips the desklet; always compare folder name with `metadata.json` `uuid`.
- **Applet folder suffix.** Searching for `weather` fails if the real folder is `weather@cinnamon.org` / `weather@yourname`; use `find ~/.local/share/cinnamon -maxdepth 2 -iname '*<term>*'`.
- **`cinnamon --replace` from an SSH/agent shell** kills the session or dies with the shell — always wrap in `setsid ... &` or use Ctrl+Alt+Esc.
- **Blank/invisible desklet that *is* enabled.** Usually a bad position/size persisted in dconf, or a missing asset; reset with `dconf reset -f /org/cinnamon/desklets/<uuid>/` and re-add.
- **Version mismatch.** Check `cs_version` in `metadata.json` against `cinnamon --version`; downgrade the desklet or update it rather than chasing JS errors.
- **No screen context available.** If you cannot see the user's desktop, never guess the widget's name — run the discovery commands above and ask the user to paste the output.
