---
name: nemo-system-utilities
description: Control and automate system utilities (file managers, package managers, settings) on Linux Cinnamon desktop
---

# system-utilities Skill

## System Utilities Skill

This skill provides automation and control capabilities for system utility applications on the Linux Cinnamon desktop.

### Supported Applications
- Files (Nemo) (/usr/bin/nemo)
- Disk Usage Analyzer (Baobab) (/usr/bin/baobab)
- Disks (GNOME Disks) (/usr/sbin/gdisks or /usr/bin/gnome-disks)
- GParted (/usr/sbin/gparted)
- Grub Customizer (/usr/sbin/grub-customizer)
- BleachBit (/usr/bin/bleachbit)
- Synaptic Package Manager (/usr/sbin/synaptic-pkexec)
- GDebi Package Installer (/usr/bin/gdebi-gtk)
- Software Manager (mintinstall) (/usr/bin/mintinstall)
- USB Image Writer (/usr/bin/mintstick)
- USB Stick Formatter (/usr/bin/mintstick)
- Passwords and Keys (seahorse) (/usr/bin/seahorse)
- Firewall Configuration (gufw) (/usr/bin/gufw)
- Print Settings (/usr/bin/system-config-printer)
- dconf Editor (/usr/bin/dconf-editor)
- GPaste (/usr/libexec/gpaste/gpaste-ui)
- Onboard (on-screen keyboard) (/usr/bin/onboard)
- Engrampa Archive Manager (/usr/bin/engrampa)
- File Roller (/usr/bin/file-roller)
- File Renamer (Bulky) (/usr/bin/bulky)
- Transmission (BitTorrent) (/usr/bin/transmission-gtk)
- Terminator (/usr/bin/terminator)
- Power Statistics (/usr/bin/gnome-power-statistics)
- Calendar (GNOME Calendar) (/usr/bin/gnome-calendar)
- Fonts viewer (/usr/bin/gnome-font-viewer)
- Online Accounts (/usr/bin/gnome-online-accounts-gtk)
- Advanced Network Configuration (/usr/bin/nm-connection-editor)
- Bluetooth Manager (blueman) (/usr/bin/blueman-manager)
- Screenshot (/usr/bin/gnome-screenshot /usr/bin/cinnamon-screenshot)
- Screensaver Config (/usr/bin/python3)
- Web Apps manager (/usr/bin/webapp-manager)
- Library (thingy) - custom tool

### Usage
```bash
# File management
nemo-open [/path/to/directory]
nemo-new [folder name]  # New folder
nemo-close  # Close Nemo

# Disk tools
disks-open  # Open GNOME Disks
gparted-open  # Open partition editor
bleachbit-open  # Open BleachBit

# Package management
synaptic-open  # Open Synaptic
gdebi-open [.deb file]  # Install .deb

# System settings
gufw-open  # Open firewall
system-config-printer-open  # Print settings
dconf-open  # Open dconf Editor

# Utilities
onboard-open  # Open on-screen keyboard
engrampa-open  # Archive manager
file-roller-open  # Archive operations
bulky-open  # File renamer
terminator-open  # Open terminal tiling

# Display & capture
gnome-screenshot-open  # Take screenshot
webapp-manager-open  # Manage web apps
```

### Available Commands
- `app-open <app>` - Open specified system utility
- `app-close <app>` - Close specified app
- `app-status <app>` - Check if app is running
- `file-manager <path>` - Open file manager at path
- `screenshot-take` - Capture screenshot (uses gnome-screenshot or cinnamon-screenshot)
- `package-manager <tool>` - Open package management tool

### Dependencies
- xdotool / wmctrl for window management
- Each app must be installed

### Example Use Cases
1. System maintenance: Quick access to disk tools, package managers
2. File operations: Consistent Nemo commands across sessions
3. System monitoring: Power stats, disk usage analysis
