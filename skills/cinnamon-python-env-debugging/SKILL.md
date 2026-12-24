---
name: cinnamon-python-env-debugging
description: Troubleshooting guide for complex Python environment issues, specifically dependency conflicts and pytest plugin loading errors in modern Python versions.
triggers: ["pytest error", "hydra import error", "python dependency conflict", "pytest11 plugin load error"]
---

# Python Environment Troubleshooting

## Overview
This skill provides a systematic approach to resolving Python environment issues, particularly when `pytest` encounters plugin loading errors due to library incompatibilities (e.g., `hydra` with Python 3.13). Use this when tests fail due to internal library imports or environment-specific runtime errors.

## Proven Procedure

1.  **Isolate the environment:**
    Ensure you are using a virtual environment that matches the expected project dependencies.
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    ```

2.  **Verify Dependency Compatibility:**
    Check if the failing library (like `hydra-core`) has a known issue with the current Python version.
    ```bash
    python -c "import hydra; print('Hydra imported successfully')"
    ```

3.  **Clean Reinstall of Plugins:**
    If `pytest11` plugin errors persist, force-reinstall `pytest` and its dependencies to resolve broken hooks.
    ```bash
    pip uninstall -y pytest pytest-cov
    pip install pytest pytest-cov
    ```

4.  **Trace Dependency Graphs:**
    If errors point to `site-packages`, identify version mismatches.
    ```bash
    pip check
    pip freeze > requirements_current.txt
    ```

## Pitfalls & Troubleshooting

*   **Python 3.13+ Incompatibilities:** Newer Python versions may deprecate `distutils` or `importlib` behaviors used by older libraries. If a library fails internally, check for a `pip install --upgrade` for that specific package.
*   **Shadowing:** Ensure there are no local directories named `hydra` or `pytest` in your current working directory that might be shadowing the installed libraries.
*   **System Python vs. Venv:** Never debug using system-wide Python. Always verify the output of `which python` and `which pytest` to ensure they point to your `.venv/bin/` folder.
