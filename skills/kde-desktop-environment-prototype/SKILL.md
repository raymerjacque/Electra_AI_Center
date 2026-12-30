---
name: kde-desktop-environment-prototype
description: Creates custom KDE-inspired Linux desktop environment prototypes and QML-based desktop shells with Python backends and testing suites.
triggers: ["create a desktop environment like KDE", "custom KDE desktop shell", "QML desktop prototype", "Linux desktop environment in Python QML"]
---

# KDE-Inspired Desktop Environment Prototype

## Overview
This skill provides a structured procedure for building and prototyping custom KDE-inspired desktop environments using Python (PyQt6/PySide6) and QML for the UI shell. It includes project scaffolding, QML mockups, interactive user surveys, and automated tests.

## Proven Procedure
1. **Define Requirements & Survey**: Create an initial planning document (`plan.md` and `requirements.txt`) outlining desired desktop features (panels, widgets, themes, launchers).
2. **Implement Backend**: Build the core application logic in Python (e.g., `main.py`) handling window management helpers, configuration loading, and signal communication.
3. **Design QML Shell UI**: Create a responsive QML desktop surface (`main.qml`) emulating a Plasma-like workspace (desktop background, taskbar panel, launcher, system tray).
4. **Test & Validate**: Write automated unit tests (`test_main.py`) using `pytest` to verify component loading, UI logic, and backend stability.

## Pitfalls & Troubleshooting
- Ensure `PyQt6` and `PyQt6-Declarative` (or equivalent QML bindings) are installed for QML integration.
- Ensure the QML engine correctly resolves local component paths and imports.
