---
name: cinnamon-vnc-dbus-fix
description: Fixes Cinnamon desktop failing to start in VNC sessions due to missing D-Bus session by using dbus-launch.
triggers: ["cinnamon vnc", "cinnamon-session exited too early", "vnc falls back to xterm", "xstartup cinnamon dbus"]
---

# Cinnamon VNC D-Bus Session Fix

## Overview
When running Cinnamon inside a VNC server (like TigerVNC), `cinnamon-session` often fails immediately with `exited too early (< 3 seconds)` because the D-Bus session bus is not running. This skill provides the correct `~/.vnc/xstartup` configuration to launch Cinnamon successfully.

## Proven Procedure
1. Edit the VNC startup script (`~/.vnc/xstartup`):
```bash
#!/bin/bash
export XKL_XMODMAP_DISABLE=1
export XDG_CURRENT_DESKTOP=Cinnamon
export GDK_BACKEND=x11
export DISPLAY=:1

# Launch Cinnamon wrapped with dbus-launch
exec dbus-launch --exit-with-session cinnamon-session
```
2. Ensure the script is executable:
```bash
chmod +x ~/.vnc/xstartup
```

## Pitfalls & Troubleshooting
- Without `dbus-launch`, VNC will silently fall back to `xterm` or close the session immediately.
- Ensure `cinnamon-session` and `dbus` packages are installed.
