---
name: cinnamon-ai-os-security-antivirus-repair
description: Procedures for resetting and repairing ClamAV Freshclam when database locks or service staleness occur.
triggers: ["repair clamav", "fix freshclam", "clamav database locked", "reset antivirus updates"]
---

# Antivirus: ClamAV Freshclam Repair

## Overview
This skill resolves common "stuck" states for `clamav-freshclam`, which frequently occur due to stale PID files, corrupt lock files, or interrupted database updates. It is applicable when virus definitions fail to update or the service refuses to start.

## Proven Procedure
To reset the Freshclam service and clear obstructions:

1.  **Stop the service:**
    ```bash
    sudo systemctl stop clamav-freshclam
    ```

2.  **Clear the lock file:**
    If the service is reporting that the database is locked or that a process is already running, remove the stale `.dat` lock file:
    ```bash
    sudo rm /var/lib/clamav/freshclam.dat
    ```

3.  **Perform a manual update:**
    Run the tool in verbose mode to force a clean database sync and identify any specific network or permission errors:
    ```bash
    sudo freshclam -v
    ```

4.  **Restart the service:**
    ```bash
    sudo systemctl start clamav-freshclam
    ```

## Pitfalls & Troubleshooting
*   **Permission Denied:** If the manual `freshclam -v` fails with permission errors, ensure the directory `/var/lib/clamav` is owned by the `clamav` user/group. Run `sudo chown -R clamav:clamav /var/lib/clamav` if ownership was corrupted.
*   **DNS/Network Issues:** If `freshclam` fails to connect, check your DNS settings or firewall. Freshclam requires direct access to `database.clamav.net`.
*   **Disk Space:** If the system partition is near capacity, `freshclam` will fail silently or hang. Check available space with `df -h`.
