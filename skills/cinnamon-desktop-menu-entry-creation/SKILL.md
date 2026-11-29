---
name: cinnamon-desktop-menu-entry-creation
description: Creates a custom .desktop launcher file in ~/.local/share/applications/ to make manually installed or compiled applications appear in the Cinnamon desktop application menu.
triggers: ["app not in menu", "add application to menu", "missing app shortcut", "create desktop launcher", "custom app menu entry"]
---

# Custom Desktop Menu Entry Creation (Cinnamon)

## Overview
When applications are compiled from source or installed manually (like custom binaries or browsers such as Ladybird), they often do not automatically register a `.desktop` file in the application menu. This skill covers how to manually create a desktop launcher entry so the application appears in the Cinnamon menu.

## Proven Procedure
1. Create a new `.desktop` file in the user's local applications directory:
   ```bash
   nano ~/.local/share/applications/<app-name>.desktop
   ```
2. Populate the file with the standard Desktop Entry structure:
   ```ini
   [Desktop Entry]
   Type=Application
   Name=<Application Name>
   Comment=<Description of the application>
   Exec=/path/to/your/binary
   Icon=/path/to/your/icon.png
   Categories=Network;WebBrowser; (or appropriate category)
   Terminal=false
   ```
3. Save and close the file. Cinnamon automatically scans `~/.local/share/applications/` and updates the application menu.

## Pitfalls & Troubleshooting
- Ensure the `Exec` path points directly to the executable binary.
- Ensure file permissions allow execution if necessary, though `.desktop` files rely on the `Exec` path permissions.
- If the menu doesn't update immediately, restart Cinnamon (`Alt+F2`, type `r`, and press Enter) or log out and back in.
