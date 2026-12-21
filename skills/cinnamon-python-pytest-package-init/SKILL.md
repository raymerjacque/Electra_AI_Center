---
name: cinnamon-python-pytest-package-init
description: Standardizes the creation of a Python package structure including __init__.py markers and a pytest-ready testing configuration.
triggers: ["python package setup", "initialize python project", "set up pytest for python package"]
---

# Python Pytest Package Initialization

## Overview
This skill automates the creation of a standard, testable Python package structure. It ensures that the package is correctly recognized by the Python interpreter and that the testing environment is configured to run tests from the root directory.

## Proven Procedure
1. Create the package directory and the required initialization file:
   ```bash
   mkdir -p <package_name>
   touch <package_name>/__init__.py
   ```
2. Create the main module (e.g., `main.py`) inside the package folder.
3. Create a test file at the root level (typically `test_main.py` or `tests/test_main.py`):
   ```bash
   touch test_main.py
   ```
4. Verify the structure by running pytest:
   ```bash
   pytest
   ```

## Pitfalls & Troubleshooting
- **ModuleNotFoundError**: Ensure the `__init__.py` file exists in the package folder; without it, Python may not treat the directory as an importable package.
- **Import Errors**: If tests cannot find the package, ensure the current directory is in the `PYTHONPATH` or that the package is installed in editable mode using `pip install -e .`.
- **Pytest discovery**: If `pytest` doesn't pick up your tests, ensure your test files are prefixed with `test_` or your test functions are prefixed with `test_`.
