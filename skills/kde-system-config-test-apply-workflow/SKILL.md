---
name: kde-system-config-test-apply-workflow
description: A standardized procedural pattern for creating configuration utilities that implement a "test-first, apply-later" workflow to ensure system stability when modifying system-level settings.
triggers: ["audio configuration", "system setting application", "test and apply script", "apply settings from UI", "safe system configuration"]
---

# System Configuration Test-Apply Workflow

## Overview
This skill provides a reusable architectural pattern for creating utilities that modify system configurations (e.g., audio, network, kernel parameters). It ensures that changes are validated via a test script before being committed to the system via a shell-based "apply" mechanism.

## Proven Procedure
1. **Define a Test Logic (Python):** Create a standalone diagnostic script (`diagnose_mic.py`) that returns a boolean status based on success criteria.
2. **Implement an Apply Script (Shell):** Create a dedicated `fix_*.sh` script that performs the actual system-level changes (e.g., `alsactl`, `pactl`, or `/etc/` file modifications).
3. **Integrate into GUI/App:** Add a "Apply Settings" button in your main application logic (`mic_tester.py`) that executes the `fix_*.sh` script only after the diagnostic script validates the configuration.
4. **Validation Loop:**
   - User initiates test.
   - App calls `diagnose_mic.py` (via `subprocess`).
   - If success, enable "Apply" button.
   - On click, execute `fix_*.sh` with elevated privileges (`pkexec` or `sudo`).

## Example Implementation (Python/Bash)
```python
# snippet from mic_tester.py
import subprocess

def apply_settings():
    try:
        # Validate before apply
        test_result = subprocess.run(["python3", "diagnose_mic.py"], capture_output=True)
        if test_result.returncode == 0:
            subprocess.run(["sudo", "./fix_mic.sh"], check=True)
            print("Settings applied successfully.")
    except Exception as e:
        print(f"Failed to apply: {e}")
```

## Pitfalls & Troubleshooting
* **Privilege Escalation:** Ensure your `fix_*.sh` scripts are correctly handled by `pkexec` or `sudoers` configurations to avoid hardcoding passwords.
* **Non-Blocking Execution:** Always use `subprocess.run` with `capture_output=True` to prevent the UI from freezing during system-level configuration changes.
* **State Sync:** Ensure the "Apply" button is programmatically disabled until the diagnostic script returns `returncode 0` to prevent applying broken configurations.
