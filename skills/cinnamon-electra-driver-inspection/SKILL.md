---
name: cinnamon-electra-driver-inspection
description: Procedures for inspecting core Electra AI Desktop Driver components and enforcing standardized coding protocols for complex system modifications.
triggers: ["electra driver inspection", "where is block and inspect", "coder guidelines", "complex codebase standards"]
---

# Electra AI Desktop Driver Inspection and Coding Standards

## Overview
This skill provides a standardized approach for interacting with the Makulu AI-OS codebase and performing deep-system diagnostics on the Electra AI Desktop Driver. It ensures consistent communication, file handling, and structural awareness of the OS core.

## Proven Procedure

### 1. Coder Guidelines for Complex Codebases
When requesting modifications or performing analysis on large system files (>40 lines), follow these rules:
*   **Path Declaration:** Always specify the target file path at the start of the code block (e.g., `/path/to/file.py`).
*   **Surgical Modifications:** Use `SEARCH`/`REPLACE` blocks to modify specific functions instead of outputting full files:
    ```
    <<<<<<< SEARCH
    [exact lines of code]
    =======
    [new code]
    >>>>>>> REPLACE
    ```
*   **Validation:** Ensure all changes are production-ready and syntax-checked before applying.

### 2. Inspecting "Block and Inspect" Functionality
If you need to audit or troubleshoot the AI's "Block and Inspect" mechanism, query the system-specific drivers directly:
*   **Diagnostic Path:** The primary control logic for desktop inspection (via AT-SPI) is located at `/usr/share/MakuluSetup/tools/electra_desktop_driver.py`.
*   **Management:** Use the **Electra AI Canvas** GUI under *System* > *Process Inspector* to view real-time socket and interface activity handled by the driver.

## Pitfalls & Troubleshooting
*   **Permissions:** Always verify `sudo` status when interacting with files under `/usr/share/MakuluSetup/`.
*   **Scope:** Do not attempt to modify the `electra_desktop_driver.py` without a backup, as it governs core AT-SPI interactions for the Cinnamon desktop environment. 
*   **Syntax:** When using Search/Replace, ensure the indentation matches the original source file exactly; otherwise, the Python interpreter will throw an `IndentationError`.
