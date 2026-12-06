---
name: ai-os-package-updater
description: Automates updating both system APT packages and user-level PIP packages, handling PEP 668 restrictions and dependency parsing errors.
triggers: ["update system and pip packages", "upgrade all packages", "run system and pip update"]
---

# OS & Python Package Update Automation

## Overview
This skill provides a robust method to update both system-level software (via `apt`) and user-level Python libraries (via `pip`). It addresses modern Linux environment constraints, specifically handling PEP 668 "externally managed environment" errors by using the `--break-system-packages` flag when appropriate and using individual package processing to avoid batch failures.

## Proven Procedure
To safely update all components, perform the following steps:

1. **Update System Packages:**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Update User-Level Pip Packages:**
   Instead of using batch commands which often fail, retrieve the list of outdated packages and iterate through them:

   ```bash
   # Identify outdated packages
   outdated_packages=$(pip3 list --outdated --format=freeze | cut -d= -f1)

   # Upgrade individually to handle potential dependency conflicts or parsing errors
   for pkg in $outdated_packages; do
       pip3 install --upgrade --user --break-system-packages "$pkg"
   done
   ```

## Pitfalls & Troubleshooting
* **PEP 668 Errors:** Modern distributions prevent installing packages into the system environment to protect system stability. If `pip` refuses to run, the `--break-system-packages` flag is required. Use it only for user-scope packages or non-essential tools.
* **Batch Command Failure:** Using `xargs` with `pip3` often fails if one package installation fails or if formatting issues occur. The `for` loop approach (above) is significantly more reliable as it continues the update process even if a single package installation errors out.
* **Privileges:** Never run `pip3` with `sudo`. Always use the `--user` flag to install/upgrade into the home directory structure.
