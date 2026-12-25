---
name: cinnamon-desktop-shortcut-installer
description: Automates the creation of .desktop launcher files in Cinnamon while handling locale-specific desktop folder naming (Desktop vs. Schreibtisch).
triggers: ["create desktop launcher", "add desktop icon", "fix missing desktop shortcut", "install desktop entry"]
---

# Cinnamon Desktop Shortcut Installer

## Overview
When deploying desktop launchers (shortcuts) on Cinnamon, the system path can vary depending on the user's locale (e.g., `~/Desktop` on English systems, `~/Schreibtisch` on German systems). This skill uses a robust bash approach to detect the correct directory and install the launcher, ensuring it appears on the desktop regardless of the system language configuration.

## Proven Procedure
To programmatically create a desktop shortcut that works across different language configurations, use the following logic:

```bash
# Define the launcher content
LAUNCHER_NAME="my-app.desktop"
CONTENT="[Desktop Entry]
Version=1.0
Name=My Application
Exec=/path/to/executable
Icon=utilities-terminal
Terminal=true
Type=Application
Categories=Utility;"

# Iterate through common desktop paths to ensure placement
for d in "$HOME/Desktop" "$HOME/Schreibtisch"; do
    if [ -d "$d" ]; then
        echo "$CONTENT" > "$d/$LAUNCHER_NAME"
        chmod +x "$d/$LAUNCHER_NAME"
    fi
done
```

## Pitfalls & Troubleshooting
- **Permissions:** Always ensure `chmod +x` is run on the created `.desktop` file; otherwise, Cinnamon will ignore it or refuse to execute it.
- **Icon Paths:** If using a custom icon, use an absolute path (e.g., `/usr/share/icons/...`) or ensure the icon exists in the standard XDG icon theme path to avoid "blank" icons.
- **Terminal Requirement:** If the app is a CLI tool (like a trading bot), ensure `Terminal=true` is set, otherwise, the process will execute in the background without user feedback.
