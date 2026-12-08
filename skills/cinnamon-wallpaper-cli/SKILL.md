---
name: cinnamon-wallpaper-cli
description: Sets the desktop wallpaper and its scaling options on the Cinnamon desktop environment using CLI commands.
triggers: ["change desktop background via terminal", "cinnamon set wallpaper command", "gsettings wallpaper cinnamon"]
---

# Cinnamon Wallpaper CLI Control

## Overview
This skill provides the necessary `gsettings` commands to change the desktop wallpaper and control how the image is displayed (stretched, zoomed, centered, etc.) within the Cinnamon desktop environment. This is useful for scripts, automation, or remote administration tasks where a GUI is unavailable or undesired.

## Proven Procedure
To change the desktop wallpaper via the command line, use the `gsettings` tool:

1.  **Set the image path:**
    ```bash
    gsettings set org.gnome.desktop.background picture-uri "file:///path/to/your/image.jpg"
    ```

2.  **Adjust the scaling/positioning (optional):**
    Choose one of the following options: `none`, `wallpaper`, `centered`, `scaled`, `stretched`, `zoom`, or `spanned`.
    ```bash
    gsettings set org.gnome.desktop.background picture-options 'stretched'
    ```

## Pitfalls & Troubleshooting
*   **File Path:** Ensure the path is an absolute path starting with `file://`. If the path is incorrect, the command may fail silently or result in a black background.
*   **Permissions:** Ensure the current user has read access to the image file.
*   **GNOME Schema:** While Cinnamon uses its own settings, it relies on the `org.gnome.desktop.background` schema for wallpaper configuration, which is standard for Gtk-based environments.
