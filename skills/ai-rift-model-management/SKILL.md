---
name: ai-rift-model-management
description: Handles troubleshooting and directory mapping for Rift Local AI models to resolve loading errors or forbidden access issues.
triggers: ["rift local ai model error", "rift ai 403 forbidden", "rift local ai model directory missing", "manage rift ai models"]
---

# Rift Local AI Model Management

## Overview
This skill resolves common "403 Forbidden" or "File Not Found" errors in the Rift Local AI interface. These issues usually stem from a mismatch between the expected model storage directory (`~/.cache/...`) and the actual persistent installation path (`~/.local/share/...`).

## Proven Procedure
To resolve model loading errors, follow these steps to verify and fix the directory structure:

1. **Locate the actual model files:**
   Run the following command to find where the model is currently stored:
   ```bash
   find ~ -name "*qw4*" -type d 2>/dev/null
   ```

2. **Verify the expected application path:**
   The Rift interface typically expects models in `~/.local/share/MakuluLinux/Electra/models/`. If it is trying to access `~/.cache/`, you must link the directory to ensure persistence and proper access:
   ```bash
   mkdir -p ~/.local/share/MakuluLinux/Electra/models/
   # Link the actual model directory to the expected path if it differs
   ln -s /path/to/found/model/directory ~/.local/share/MakuluLinux/Electra/models/qw4-ai-os-v1
   ```

3. **Check Directory Permissions:**
   Ensure the current user owns the model directory:
   ```bash
   sudo chown -R $USER:$USER ~/.local/share/MakuluLinux/Electra/models/
   ```

## Pitfalls & Troubleshooting
*   **Case Sensitivity:** Ensure that the directory names match exactly what the application configuration expects.
*   **Path Mismatch:** If you receive a 403 error, the application might be trying to scan a system directory it doesn't have permission to read; moving the model to `~/.local/share/` (home directory) usually bypasses this.
*   **Symlinks:** If a manual download was performed into
