---
name: cinnamon-vnc-dbus-launch
description: Fix Cinnamon desktop exiting immediately in VNC sessions due to missing D-Bus session by wrapping startup in dbus-launch.
triggers: ["cinnamon vnc", "cinnamon-session exited too early", "vnc xstartup cinnamon", "dbus-launch cinnamon-session"]
---

# Cinnamon VNC Startup with D-Bus Launch

## Overview
When running Cinnamon desktop inside a VNC server (like TigerVNC), `cinnamon-session` often fails immediately with "exited too early (< 3 seconds)" because a D-Bus session bus is not automatically present or exported. This causes the VNC server to fall back to `xterm`. Wrapping the session start with `dbus-launch --exit-with-session` solves this.

## Proven Procedure
1. Edit the VNC startup script (`~/.vnc/xstartup`):
```bash
#!/bin/bash
export XKL_XMODMAP_DISABLE=1
export XDG_CURRENT_DESKTOP=Cinnamon
export GDK_BACKEND=x11
export DISPLAY=:1

# Start Cinnamon wrapped with D-Bus session
exec dbus-launch --exit-with-session cinnamon-session
```
2. Make sure the script is executable:
```bash
chmod +x ~/.vnc/xstartup
```

## Pitfalls & Troubleshooting
- Ensure `dbus-x11` package is installed on the system if `dbus-launch` is missing.
- Do not omit `exec` so that the VNC session properly tracks the main session process.
