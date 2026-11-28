---
name: cinnamon-thunderbird-tray-indicator
description: Configures Thunderbird to run in the Cinnamon system tray (panel) on startup and handle mail notifications correctly.
triggers: ["thunderbird to panel", "thunderbird system tray icon", "thunderbird startup minimize to tray", "keep thunderbird in cinnamon panel"]
---

# Thunderbird System Tray Integration (Cinnamon)

## Overview
This skill provides the necessary configuration steps to force Mozilla Thunderbird to "minimize to tray" on startup, ensuring it sits in the Cinnamon panel and provides mail notifications without cluttering the taskbar.

## Proven Procedure
To ensure Thunderbird remains in the system tray and starts minimized:

1.  **Enable Thunderbird System Tray Support:**
    *   Open Thunderbird.
    *   Go to **Settings** (or Preferences).
    *   Navigate to **General**.
    *   Scroll down to the **System Integration** section.
    *   Check the box for **"Minimize to system tray"**.
    *   (Optional but recommended) Ensure **"Show a systray notification when new messages arrive"** is checked.

2.  **Add to Startup Applications:**
    *   Open the Cinnamon **System Settings**.
    *   Click on **Startup Applications**.
    *   Click the **+** (Add) button.
    *   Select **"Choose application"**.
    *   Find **Thunderbird** in the list and click **Add**.
    *   *Critical Step:* Modify the command line for the entry to force it to start minimized. Edit the command field to look like this:
        `thunderbird --suppress-first-window-on-restore`
        *(Note: Some versions may simply require `thunderbird` if the "Minimize to system tray" setting is strictly respected).*

3.  **Ensure Applet Availability:**
    *   Right-click the Cinnamon panel.
    *   Select **Applets**.
    *   Ensure the **"System Tray"** applet is active. If it is missing, Thunderbird will have nowhere to dock its icon.

## Pitfalls & Troubleshooting
*   **Icon Missing:** If Thunderbird closes to the background but you don't see an icon, ensure the **System Tray** applet is added to your Cinnamon panel.
*   **Third-Party Extensions:** If native "Minimize to tray" settings are missing in specific Thunderbird builds, install the **"MinimizeToTray Reanimated"** extension (or similar modern forks) via the Thunderbird Add-ons manager.
*   **Startup Conflict:** If Thunderbird opens a full window on startup despite these settings, the command line argument `--suppress-first-window-on-restore` or simply `--minimized` (depending on the Thunderbird version) is often required.
