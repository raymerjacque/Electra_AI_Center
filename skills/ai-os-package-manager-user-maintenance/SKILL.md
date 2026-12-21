---
name: ai-os-package-manager-user-maintenance
description: Handles automated updates for both system packages (apt) and user-space python packages (pip) while avoiding common flag compatibility errors.
triggers: ["update system and user packages", "upgrade python packages", "update user pip packages", "refresh system maintenance"]
---

# User & System Package Maintenance

## Overview
This skill provides a reliable method to synchronize system-wide packages via `apt` and user-specific Python packages via `pip`. It accounts for known CLI flag limitations in `pip` (specifically avoiding invalid flag combinations like `--outdated` with `--format=freeze`) to ensure the maintenance task completes successfully.

## Proven Procedure

### 1. System Package Update
```bash
sudo apt update && sudo apt upgrade -y
```

### 2. User Python Package Update
To safely identify and upgrade only user-installed outdated packages:
```bash
pip3 list --user --outdated --format=columns | tail -n +3 | awk '{print $1}' | xargs -n1 pip3 install --upgrade --user
```

## Pitfalls & Troubleshooting
*   **Pip Flag Incompatibility**: Do not use `--format=freeze` in conjunction with `--outdated`. This combination triggers an error in many versions of `pip`. Always use `--format=columns` or standard output when parsing lists for upgrades.
*   **xargs Exit 123**: If `xargs` fails, it may be due to an empty list being piped. The `tail -n +3` command helps strip headers, but if no packages are outdated, the command may return an error depending on the shell environment.
*   **Permissions**: Ensure the upgrade is performed using the `--user` flag to avoid conflicts with system-managed Python packages installed via `apt`.
