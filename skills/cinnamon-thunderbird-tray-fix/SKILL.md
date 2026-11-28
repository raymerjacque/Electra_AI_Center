---
name: cinnamon-thunderbird-tray-fix
description: Adds system tray integration and minimize-to-tray functionality to Thunderbird using the Birdtray utility.
triggers: ["thunderbird minimize to tray", "thunderbird system tray icon missing", "minimize thunderbird to system tray", "install birdtray"]
---

# Thunderbird System Tray & Minimize Integration

## Overview
Thunderbird removed native system tray support in recent versions. This skill utilizes `birdtray`, a lightweight external utility, to restore the ability to minimize Thunderbird to the system tray, display unread counts, and control Thunderbird's lifecycle from the Cinnamon panel.

## Proven Procedure
1.  **Install the utility:**
    ```bash
    sudo apt update
    sudo apt install birdtray
    ```

2.  **Initial Setup:**
    *   Launch **Birdtray** from the application menu.
    *   Right-click the new tray icon that appears in the Cinnamon panel.
    *   Select **Settings**.
    *   Enable the option **"Start Thunderbird with Birdtray"** (this ensures the app manages the Thunderbird process lifecycle).
    *   Configure notification and unread count preferences within the Birdtray settings window to match your workflow.

## Pitfalls & Troubleshooting
*   **Conflict:** If Thunderbird is already running, you may need to close it fully before Birdtray can take over management.
*   **Startup:** Ensure Birdtray is added to your **"Startup Applications"** in Cinnamon settings if you want this functionality to persist after a reboot. If you don't add it to startup, the tray integration will not activate automatically when you log in.
*   **Dependencies:** On some lighter versions of MakuluLinux, you may need to ensure `libqt5core5a` or equivalent Qt5 dependencies are present, though `apt` usually handles this automatically.
