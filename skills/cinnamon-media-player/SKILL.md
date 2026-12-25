---
name: cinnamon-media-player
description: Control and automate media players (VLC, mpv, Rhythmbox) on Linux Cinnamon desktop
---

# media-player Skill

## Media Player Skill

This skill provides automation and control capabilities for media players on the Linux Cinnamon desktop.

### Supported Media Players
- VLC media player (/usr/bin/vlc)
- mpv Media Player (/usr/bin/mpv)
- Rhythmbox (/usr/bin/rhythmbox)

### Usage
```bash
# Play a file
vlc-play "/path/to/file.mp3"
mpv-play "/path/to/file.mp3"
rhythmbox-play "/path/to/file.mp3"

# Control playback
vlc-pause
mpv-pause
rhythmbox-pause

vlc-next
mpv-next
rhythmbox-next

vlc-previous
mpv-previous
rhythmbox-previous

vlc-stop
mpv-stop
rhythmbox-stop

# Get status
vlc-status
mpv-status
rhythmbox-status
```

### Available Commands
- `player-open <player> <file>` - Open media file in specified player
- `player-play <player>` - Start/resume playback
- `player-pause <player>` - Toggle pause
- `player-next <player>` - Skip to next track
- `player-previous <player>` - Skip to previous track
- `player-stop <player>` - Stop playback
- `player-status <player>` - Check playback status

### Dependencies
- playerctl (for D-Bus control of media players)
- Each player must be installed and running

### Example Use Cases
1. Queue management: Queue multiple files across players
2. Cross-player control: Same shortcuts work for VLC, mpv, or Rhythmbox
3. Notification: Show playback status in desktop notifications
