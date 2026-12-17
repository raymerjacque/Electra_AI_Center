---
name: python-runtime-debugging
description: Diagnoses and resolves common Python environment issues such as "Failed to import encodings module" by inspecting and fixing PATH and environment variables.
triggers: ["python encodings error", "Fatal Python error Failed to import encodings", "python environment variable fix", "troubleshoot pythonpath"]
---

# Python Runtime Debugging

## Overview
This skill addresses "Fatal Python error: Failed to import encodings module" and related runtime failures caused by misconfigured environment variables or broken Python installations. It provides a systematic approach to resetting the Python environment to a clean state.

## Proven Procedure
If you encounter `Fatal Python error: Failed to import encodings module`, perform the following steps to isolate and resolve the configuration issue:

### 1. Inspect Environment Variables
Check if `PYTHONHOME` or `PYTHONPATH` are forcing the interpreter to look in the wrong directory:
```bash
echo $PYTHONHOME
echo $PYTHONPATH
```

### 2. Isolate the Variable
If the commands above return paths, unset them temporarily to test if the system python recovers:
```bash
unset PYTHONHOME
unset PYTHONPATH
python3 -c "print('Python is working')"
```
If this resolves the issue, remove the `export` lines for these variables from your shell configuration files (e.g., `~/.bashrc`, `~/.zshrc`, or `~/.profile`).

### 3. Validate Binary Path
Determine which binary is being executed:
```bash
which python3
```
*   If this points to a Virtual Environment, ensure the virtual environment directory exists. If it was deleted, the symlink will be broken. Re-create the venv using `python3 -m venv <path>`.
*   If it points to a local custom build, ensure the folder hasn't been moved or renamed.

## Pitfalls & Troubleshooting
*   **Persistent Shell Configs:** If unsetting the variables fixes the issue, remember that simply running `unset` in your current terminal won't fix future terminal sessions. You **must** edit your shell's rc file (`~/.bashrc` or `~/.zshrc`) to permanently remove the problematic `export` statements.
*   **System Python Corruption:** If unsetting variables does not fix the issue, the system python library path may be truly broken. In this case, use the package manager to reinstall the base python package (e.g., `sudo apt install --reinstall python3`).
