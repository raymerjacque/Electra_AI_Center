---
name: kde-acrylic-desktop-setup
description: Automates the configuration of a glassmorphism/acrylic visual environment in KDE Plasma, including blur, floating panel layouts, and adaptive widget placement.
triggers: ["setup kde glassmorphism", "apply acrylic theme kde", "kde aesthetic automation", "configure floating plasma panels"]
---

# KDE Acrylic Desktop Setup

## Overview
This skill provides a programmatic way to transform a standard KDE Plasma desktop into an "Acrylic/Glassmorphism" themed environment. It uses `kwriteconfig6` (or `kwriteconfig5` depending on Plasma version) to modify settings without manual GUI navigation, ensuring consistent aesthetic application across installations.

## Proven Procedure
To implement the "Acrylic" look, execute the following configuration sequence via terminal:

1. **Enable Transparency and Blur:**
   ```bash
   # Enable KWin Blur effect
   kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled true
   # Set Blur strength/quality (requires restarting kwin)
   kwriteconfig6 --file kwinrc --group Effect-blur --key cacheSize 2000
   
   # Force transparency for panel backgrounds
   kwriteconfig6 --file plasma-org.kde.plasma.desktop-appletsrc --group Containments --group 1 --group Configuration --group Appearance --key transparency 0.5
   ```

2. **Configure Floating Panel (Dock style):**
   ```bash
   # Set panel to floating mode
   kwriteconfig6 --file plasma-shell-appletsrc --group PlasmaViews --group Panel --key floating true
   ```

3. **Refresh Plasma Shell:**
   ```bash
   kquitapp6 plasmashell || killall plasmashell
   kstart6 plasmashell > /dev/null 2>&1 &
   ```

## Pitfalls & Troubleshooting
*   **Version Mismatch:** Ensure you check if the system uses `kwriteconfig5` or `kwriteconfig6`. Plasma 6 is the standard for modern installations; using the wrong one will fail to apply settings.
*   **Effect Activation:** KWin effects often require a compositor restart. Always trigger `kquitapp6 plasmashell` after bulk configuration changes.
*   **Permissions:** Do not run these commands as `root`. Desktop configuration files are specific to the user profile and must be modified by the current active user.
*   **GPU Hardware:** If transparency causes screen flickering, ensure that the compositor backend is set to OpenGL (usually `kwriteconfig6 --file kwinrc --group Compositing --key Backend OpenGL`).
