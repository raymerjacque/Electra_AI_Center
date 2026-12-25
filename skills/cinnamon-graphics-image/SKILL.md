---
name: cinnamon-graphics-image
description: Control and automate graphics and image tools (VLC, mpv, nomacs, etc.) on Linux Cinnamon desktop
---

# graphics-image Skill

## Graphics & Image Tools Skill

This skill provides automation and control capabilities for graphics and image applications on the Linux Cinnamon desktop.

### Supported Applications
- VLC media player (/usr/bin/vlc) - also for image slideshow viewing
- mpv Media Player (/usr/bin/mpv) - image viewing support
- nomacs (/usr/bin/nomacs) - image viewer
- ImageMagick display (/usr/bin/display-im7.q16) - image viewer
- Drawing (/usr/share/.../drawing) - drawing tool
- PhotoCraft (/usr/share/pdfcraft/pdfcraft) - image/photo tool
- Pix (/usr/bin/pix) - image viewer
- Rea (/usr/share/.../rea-app) - audio/photo tool

### Usage
```bash
# Open images and media
vlc-open "/path/to/image.jpg"
mpv-open "/path/to/image.png"
nomacs-open "/path/to/image.jpg"
display-open "/path/to/image.png"  # ImageMagick
drawing-open  # Open Drawing app
photocraft-open "/path/to/file"
pix-open "/path/to/image.jpg"

# Control playback (also controls image slideshow)
vlc-next  # Next image in slideshow
vlc-previous  # Previous image
mpv-next
mpv-previous

# Get status
vlc-status
nomacs-status
display-status
```

### Available Commands
- `app-open <app>` - Open specified graphics app
- `app-close <app>` - Close specified app
- `app-status <app>` - Check if app is running
- `image-viewer <viewer> <file>` - Open image in specified viewer
- `slideshow-next` / `slideshow-previous` - Navigate image slideshows

### Dependencies
- xdotool / wmctrl for window management
- Each app must be installed

### Example Use Cases
1. Image review: Cycle through images across viewers
2. Format conversion: Use ImageMagick display operations
3. Slideshow mode: Automatic image cycling
