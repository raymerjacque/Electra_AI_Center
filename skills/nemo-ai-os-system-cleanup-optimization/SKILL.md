---
name: nemo-ai-os-system-cleanup-optimization
description: Standardized procedure for clearing package cache, orphaned dependencies, and trimming excessive system logs to optimize system performance and storage.
triggers: ["clean system", "clear storage", "remove unused packages", "optimize system performance", "clear logs"]
---

# OS System Cleanup & Optimization

## Overview
This skill consolidates standard system maintenance tasks, including removing obsolete packages, cleaning the apt cache, and limiting systemd journal sizes. This should be triggered when the user reports system sluggishness or low disk space.

## Proven Procedure
Run the following commands in the terminal to perform a comprehensive cleanup:

1.  **Clean APT Package Cache & Dependencies:**
    Removes cached package files and unused dependencies (orphaned packages).
    ```bash
    sudo apt-get autoremove -y && sudo apt-get autoclean && sudo apt-get clean
    ```

2.  **Limit Systemd Journal Size:**
    Prevents logs from consuming excessive disk space by keeping only the last 100MB.
    ```bash
    sudo journalctl --vacuum-size=100M
    ```

3.  **Clear User Thumbnails (Optional/Nemo specific):**
    If the file manager feels slow, clearing the thumbnail cache often helps.
    ```bash
    rm -rf ~/.cache/thumbnails/*
    ```

## Pitfalls & Troubleshooting
*   **Apt-get autoremove:** Be cautious if you have manually installed dependencies that might be flagged as "unused." Always review the list of packages to be removed before confirming with 'Y'.
*   **Journalctl:** If you are actively debugging a system crash, do not vacuum the logs until you have exported them, as this action deletes historical data.
*   **Permissions:** Always ensure the user has sudo privileges, as these commands modify system-wide files and logs.
