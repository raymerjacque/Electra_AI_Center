---
name: cinnamon-browser-control
description: Control and automate web browsers (Brave, Chrome, Firefox) on Linux Cinnamon desktop
---

# browser-control Skill

## Browser Control Skill

This skill provides automation and control capabilities for web browsers on the Linux Cinnamon desktop.

### Supported Browsers
- Brave Web Browser (/usr/bin/brave-browser-stable)
- Google Chrome (/usr/bin/google-chrome-stable)  
- Firefox ESR (/usr/lib/firefox-esr/firefox-esr)

### Usage
```bash
# Open a URL in a specific browser
brave-open "https://example.com"
chrome-open "https://example.com"
firefox-open "https://example.com"

# Close a browser instance
brave-close
chrome-close
firefox-close

# Get browser status
brave-status
chrome-status
firefox-status
```

### Available Commands
- `browser-open <url> <browser>` - Open URL in specified browser
- `browser-close <browser>` - Close specified browser
- `browser-status <browser>` - Check if browser is running
- `browser-ls` - List open browser windows

### Dependencies
- xdotool (for window management)
- wmctrl (for window operations)
- Each browser must be installed via APT or Flatpak

### Example Use Cases
1. Automated research: Open multiple tabs across browsers
2. Window management: Tile browsers across workspaces
3. Quick access: Keyboard shortcuts to switch between browsers
