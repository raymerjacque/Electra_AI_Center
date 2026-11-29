---
name: ai-os-package-manager-advanced
description: Automates system-wide apt updates and robust user-level pip package upgrades, handling externally-managed environment restrictions.
triggers: ["update packages", "upgrade all software", "update pip packages", "refresh system and python packages"]
---

# Advanced Package Manager (System & Pip)

## Overview
This skill handles the comprehensive update of the system via `apt` and user-level Python packages via `pip`. It includes specific handling for modern Linux distributions that enforce "externally-managed-environment" policies, ensuring pip updates succeed even when standard methods fail.

## Proven Procedure
To safely and effectively update both system and user-level packages, execute the following procedure:

1. **Update System Packages:**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Update User Pip Packages (Robust Method):**
   The following command bypasses `externally-managed-environment` errors by iterating through outdated packages and applying the `--break-system-packages` flag where necessary (for user-level environments where appropriate).

   ```bash
   pip3 list --outdated --format=columns | tail -n +3 | awk '{print $1}' | while read pkg; do 
       pip3 install --upgrade --user --break-system-packages "$pkg"
   done
   ```

## Pitfalls & Troubleshooting
* **`--format=freeze` conflict:** Do not use `--format=freeze` with `--outdated` in `pip list`, as they are incompatible. Use `--format=columns` or the default output, then parse using `awk` or `cut`.
* **Externally Managed Environment:** Modern distributions often block `pip install` globally. The use of `--break-system-packages` is required for legacy user-space maintenance. If this remains blocked, the user should consider using `pipx` for isolated application installation.
* **xargs vs while loop:** Using a `while` loop is safer than `xargs` when you need to handle potential errors package-by-package or when interaction is required, as it prevents the entire process from failing if a single package upgrade encounters a dependency conflict.
