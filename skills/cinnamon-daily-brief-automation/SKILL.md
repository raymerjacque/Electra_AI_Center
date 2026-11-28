---
name: cinnamon-daily-brief-automation
description: Troubleshooting and configuring the Daily Brief notification script for the Cinnamon desktop environment.
triggers: ["daily brief not working", "fix daily brief notification", "configure daily-brief.py", "troubleshoot daily summary script"]
---

# Cinnamon Daily Brief Automation

## Overview
This skill handles the configuration and troubleshooting of the `daily_brief.py` script, which is responsible for aggregating system status or personal reminders and pushing them to the Cinnamon desktop notification system. Use this when the daily brief fails to trigger or display notifications.

## Proven Procedure
The automation relies on the `jarvis_helper.py` library and standard system notifications. If the brief fails:

1.  **Verify Script Paths:** Ensure the scripts reside in the expected framework directory:
    `/home/$USER/.electra/skills/cinnamon-jarvis-automation-framework/`
2.  **Check Variable Initialization:** Open `daily_brief.py` and ensure the `msg` variable is correctly formatted before the notification call.
3.  **Validate Notification Command:** The script must use `notify-send` to communicate with the Cinnamon notification daemon:
    ```bash
    notify-send "Daily Brief" "$msg" --icon=dialog-information
    ```
4.  **Test Execution:** Run the script manually to verify it fires without syntax errors:
    ```bash
    python3 /home/$USER/.electra/skills/cinnamon-jarvis-automation-framework/daily_brief.py
    ```

## Pitfalls & Troubleshooting
*   **Missing `msg` variable:** A common failure point is the notification command trying to send an undefined or null variable. Always ensure data aggregation occurs before the notification command.
*   **Permissions:** Ensure the Python script has execution permissions: `chmod +x daily_brief.py`.
*   **Cinnamon Notification Daemon:** If notifications are suppressed, check the Cinnamon "Notifications" settings in System Settings to ensure alerts are not set to "Do Not Disturb" mode.
