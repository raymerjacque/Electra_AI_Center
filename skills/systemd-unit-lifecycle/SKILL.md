---
name: systemd-unit-lifecycle
description: Procedures for creating, verifying, and maintaining systemd unit files, including correcting legacy path references.
triggers: ["create systemd service", "verify systemd unit", "fix legacy systemd paths", "systemd-analyze verify"]
---

# systemd-unit-lifecycle

## Overview
This skill provides a standard workflow for creating and validating systemd unit files. It includes the mandatory verification step using `systemd-analyze` and the cleanup of legacy paths (e.g., migrating `/var/run/` to `/run/`) to ensure system stability.

## Proven Procedure
1. **Create the Unit File:** Define the service in `~/.config/systemd/user/` (for user services) or `/etc/systemd/system/` (for system services).
   ```ini
   [Unit]
   Description=Service Description
   
   [Service]
   ExecStart=/path/to/command
   
   [Install]
   WantedBy=default.target
   ```
2. **Validate the Unit:** Always run the following command before enabling the service:
   ```bash
   systemd-analyze verify ./your-service-file.service
   ```
3. **Handle Path Warnings:** If the output identifies legacy references (e.g., `/var/run/` should be `/run/`), edit the indicated file and update the path to the modern standard.

## Pitfalls & Troubleshooting
- **Permission Denied:** Ensure you are using `sudo` for files in `/etc/systemd/system/`.
- **Validation Errors:** `systemd-analyze verify` will flag syntax errors. Do not ignore these, as they may prevent the service from starting or cause silent failures.
- **Reloading:** After creating or modifying a unit file, always execute `systemctl daemon-reload` (or `systemctl --user daemon-reload`) to register changes with the systemd manager.
