---
name: cinnamon-clamav-freshclam-status
description: Verifies if the ClamAV database updater service is running correctly and triggers a manual update if necessary.
triggers: ["check clamav status", "is freshclam working", "verify virus database update", "how to update clamav database"]
---

# ClamAV Freshclam Status & Verification

## Overview
This skill provides the standard procedure for verifying the health and status of the `clamav-freshclam` daemon on a MakuluLinux system. It is useful for ensuring the virus signature database is up-to-date and identifying if the background update service has encountered any errors.

## Proven Procedure
1.  **Check Service Status:**
    To determine if the update daemon is running as expected, run:
    ```bash
    systemctl status clamav-freshclam
    ```
    *   Look for `active (running)` in the status line.
    *   Review the final log lines for "Database updated" or "Database is up to date."

2.  **Manual Update Trigger:**
    If the service is failing, or you suspect the database is stale and need an immediate update, run:
    ```bash
    sudo freshclam
    ```
    *   This command bypasses the scheduled interval and forces a check against the official ClamAV servers.

3.  **Restarting the Service:**
    If the service is dead or in an error state, attempt to restart it:
    ```bash
    sudo systemctl restart clamav-freshclam
    ```

## Pitfalls & Troubleshooting
*   **Networking Issues:** If `freshclam` fails with "Can't download," ensure your firewall isn't blocking DNS or HTTP/HTTPS traffic to the ClamAV servers.
*   **Permission Denied:** Always ensure you are using `sudo` for `freshclam` and `systemctl` commands, as updating the database requires write access to `/var/lib/clamav/`.
*   **Disk Space:** If the update consistently fails, check available disk space on the partition hosting `/var/lib/clamav/`, as signature databases can grow significantly.
