---
name: clamav-freshclam-reset
description: Troubleshoots and resolves stuck or failed ClamAV database updates by removing stale lock files and forcing a manual update.
triggers: ["fix clamav update", "freshclam stuck", "clamav-freshclam service failed", "reset clamav database update"]
---

# ClamAV Freshclam Reset Procedure

## Overview
This skill resolves issues where the `clamav-freshclam` daemon hangs or fails to update the virus database. It is commonly caused by stale PID files (`freshclam.pid`) preventing the service from restarting or initiating a new update cycle.

## Proven Procedure
To reset the service and force an update, execute the following commands in order:

1. **Stop the daemon:**
   ```bash
   sudo systemctl stop clamav-freshclam
   ```

2. **Remove the stale lock/PID file:**
   *Note: If the file does not exist, this step can be safely skipped.*
   ```bash
   sudo rm /var/lib/clamav/freshclam.pid
   ```

3. **Force a manual update (to verify connectivity and integrity):**
   ```bash
   sudo freshclam -v
   ```

4. **Restart the daemon:**
   ```bash
   sudo systemctl start clamav-freshclam
   ```

## Pitfalls & Troubleshooting
*   **Permission Errors:** Ensure you are running with `sudo`. If `freshclam` continues to fail with permission errors, check ownership of the database directory: `sudo chown -R clamav:clamav /var/lib/clamav`.
*   **Network Timeouts:** If the manual update in Step 3 fails with network errors, verify your internet connection or proxy settings in `/etc/clamav/freshclam.conf`.
*   **Disk Space:** If the database download fails consistently, ensure there is sufficient disk space available in `/var/lib/clamav`.
