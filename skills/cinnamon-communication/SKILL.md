---
name: cinnamon-communication
description: Control and automate communication apps (Thunderbird, Zoom, Discord, Telegram) on Linux Cinnamon desktop
---

# communication Skill

## Communication Skill

This skill provides automation and control capabilities for communication applications on the Linux Cinnamon desktop.

### Supported Applications
- Thunderbird (/usr/bin/thunderbird)
- Zoom Workplace (/usr/bin/zoom)
- Discord (Flatpak: com.discordapp.Discord)
- Telegram (Flatpak: org.telegram.desktop)
- Warpinator (/usr/bin/warpinator)

### Usage
```bash
# Open applications
thunderbird-open
zoom-open
discord-open
telegram-open

# Close applications
thunderbird-close
zoom-close
discord-close
telegram-close

# Check status
thunderbird-status
zoom-status
discord-status
telegram-status

# Send messages (where supported)
telegram-message "<recipient>" "<message>"
```

### Available Commands
- `app-open <app>` - Open specified communication app
- `app-close <app>` - Close specified communication app
- `app-status <app>` - Check if app is running
- `app-window-list <app>` - List open windows

### Dependencies
- xdotool / wmctrl for window management
- Flatpak CLI for Flatpak apps (discord, telegram)
- Each app must be installed

### Example Use Cases
1. Quick switching: Keyboard shortcuts to toggle between comms apps
2. Window tiling: Automatically tile Zoom/Telegram windows
3. Status monitoring: Check which comms app is active
