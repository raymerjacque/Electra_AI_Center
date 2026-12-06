---
name: cinnamon-update-manager-gpg-error-fix
description: Fixes Update Manager failures caused by repository "Suite" mismatches (stable/testing) or expired GPG keys in MakuluLinux.
triggers: ["update manager failed", "repository suite changed", "GPG error makululinux", "expired key signature apt", "apt update failed suite mismatch"]
---

# Update Manager Repository & GPG Error Fix

## Overview
This skill resolves common Update Manager crashes in MakuluLinux (Cinnamon) caused by repository metadata changes (e.g., suite switching from 'stable' to 'testing') or expired GPG repository keys. It forces the system to re-import the keys and ignore the suite mismatch constraint, allowing the update process to proceed.

## Proven Procedure
1.  **Refresh GPG Keys:**
    First, ensure the system has the latest repository keys to resolve the `EXPKEYSIG` error.
    ```bash
    sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-keys <KEY_ID_FROM_ERROR>
    # Or, if using the specific Makulu fix:
    wget -qO - https://deb.makululinux.com/archive.key | sudo apt-key add -
    ```

2.  **Bypass Suite Mismatch:**
    If `apt update` complains about the repository suite change (e.g., 'stable' to 'testing'), invoke the update with the allow-change flag:
    ```bash
    sudo apt update --allow-releaseinfo-change
    ```

3.  **Clean and Finalize:**
    Once the update is successful, clear the cache and update the system:
    ```bash
    sudo apt clean
    sudo apt update
    sudo apt dist-upgrade -y
    ```

## Pitfalls & Troubleshooting
*   **Persistent Errors:** If the suite mismatch persists, ensure the repository source list (`/etc/apt/sources.list.d/`) points to the correct URL provided by Makulu support documentation, as sometimes manual edits are required if the repository structure is fundamentally changed.
*   **Key Server Issues:** If `keyserver.ubuntu.com` is unreachable, try `hkp://keyserver.ubuntu.com:80`.
*   **Update Manager UI:** If the GUI Update Manager continues to crash after running the commands, close it completely and restart it from the terminal using `mintupdate` (or the specific Makulu equivalent) to see if it clears the error cache.
