---
name: cinnamon-ai-os-package-manager-updater
description: Automates the process of updating system (apt) and user (pip) packages while handling common lock conflicts and pip version incompatibilities.
triggers: ["update system packages", "upgrade all packages", "refresh pip packages", "apt update and pip upgrade"]
---

# Package Manager & Pip Updater

## Overview
This skill executes a robust update sequence for the OS (via `apt`) and the user's local Python environment (via `pip`). It is designed to handle potential lock file contention during system updates and uses version-compatible commands to refresh user-level Python packages.

## Proven Procedure

### 1. System Update (apt)
To ensure system packages are updated without interfering with existing package locks or volatile UI processes:
```bash
# Wait for apt lock if necessary, then perform update
sudo apt update && sudo apt upgrade -y
```

### 2. User Pip Update
To update all `--user` installed pip packages safely, use the JSON output format (compatible with newer pip versions) to parse and upgrade outdated packages:
```bash
# Retrieve outdated packages and upgrade them
pip3 list --outdated --format=json | python3 -c "import sys, json; packages = [p['name'] for p in json.load(sys.stdin)]; print('\n'.join(packages))" | xargs -n1 pip3 install --upgrade --user
```

## Pitfalls & Troubleshooting
*   **Lock File Conflicts:** If `apt` fails with "Could not open lock file /var/lib/dpkg/lock", wait 30 seconds for background system updates to finish or kill the holding process (if you have sufficient permissions) before retrying.
*   **Pip Command Incompatibility:** Using `--format=freeze` combined with `--outdated` is often deprecated or broken in newer versions of pip (22.3+). The `json` output method is the standard, future-proof approach for scripting package upgrades.
*   **Permissions:** Always use `--user` flag for pip to avoid modifying system-level Python files installed by `apt`.
