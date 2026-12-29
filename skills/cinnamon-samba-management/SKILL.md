---
name: cinnamon-samba-management
description: Reinstalls the Samba package suite and validates that the smbd service is correctly running and enabled.
triggers: ["reinstall samba", "fix samba", "check samba status", "smbd service error"]
---

# Samba Management and Verification

## Overview
This skill provides a reliable method to reinstall Samba and verify the integrity of the `smbd` daemon. It is useful when file sharing fails due to corrupted package states or service initialization errors.

## Proven Procedure
1. **Reinstall Samba packages**:
   Execute the following command to ensure all files are re-written to the disk:
   ```bash
   sudo apt-get install --reinstall samba -y
   ```

2. **Verify Service Status**:
   Confirm that the `smbd` daemon is active and running:
   ```bash
   sudo systemctl restart smbd
   sudo systemctl status smbd
   ```

3. **Check for Dependencies**:
   If issues persist, ensure that auxiliary services are functional:
   ```bash
   sudo systemctl status nmbd
   ```

## Pitfalls & Troubleshooting
- **Missing Sudo**: Always ensure the command is executed with `sudo` privileges.
- **Service Conflicts**: If `smbd` fails to start, check the logs for file locks or configuration syntax errors:
  ```bash
  testparm
  journalctl -u smbd -n 50
  ```
- **Configuration Overwrites**: Reinstalling via `apt-get` typically preserves existing `/etc/samba/smb.conf` files, but ensure your custom configuration has not been moved to a `.dpkg-dist` file during the process.
