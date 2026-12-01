---
name: cinnamon-autostart-management
description: Disables or manages problematic autostart applications in Cinnamon by modifying their .desktop files in ~/.config/autostart.
triggers: ["disable autostart app", "fix overheating process autostart", "stop background process on login", "manage startup applications command line"]
---

# Cinnamon Autostart Management

## Overview
This skill automates the process of identifying, terminating, and permanently disabling resource-heavy or problematic applications that launch automatically upon user login in a Cinnamon desktop environment. It specifically targets `.desktop` files located in `~/.config/autostart/`.

## Proven Procedure
To disable an application that is consuming excessive CPU/RAM on startup:

1.  **Identify the process:**
    Use `top` or `htop` to find the CPU/RAM-heavy process and identify the associated executable.
2.  **Find the Autostart entry:**
    Search for the application's configuration file in the autostart directory:
    ```bash
    grep -l "Name_of_App" ~/.config/autostart/*.desktop
    ```
3.  **Disable the service:**
    Modify the configuration file to prevent it from starting in the future. Append `X-GNOME-Autostart-enabled=false` to the file:
    ```bash
    echo "X-GNOME-Autostart-enabled=false" >> ~/.config/autostart/your-app.desktop
    ```
    *Note: Even in Cinnamon, these files often use the GNOME desktop entry standard.*

## Pitfalls & Troubleshooting
*   **Permissions:** Ensure you are editing the file in the user's home directory (`~/.config/`) rather than system-wide locations unless necessary.
*   **Reversion:** If you need to re-enable the application later, simply open the file and change `X-GNOME-Autostart-enabled=false` to `true` or delete the line.
*   **Multiple Entries:** If multiple `.desktop` files exist for the same app, you may need to check `/etc/xdg/autostart/` as well (though these are system-wide and usually require copying to `~/.config/autostart/` to override).
