---
name: kde-ui-project-foundation
description: Standardizes the process for capturing user requirements via a structured survey and initializing a Python/PyQt6/QML project for desktop interface development.
triggers: ["project requirements survey", "QML application setup", "desktop environment UI planning"]
---

# KDE/QML UI Project Foundation

## Overview
This skill provides a standardized workflow for initiating UI-heavy projects (desktop environments or complex interfaces). It includes a structured template for gathering user preferences (via survey) and the necessary configuration for PyQt6/QML development.

## Proven Procedure

### 1. Requirements Capture (`plan.md`)
Always initialize a `plan.md` with a structured "User Survey" and "Wishes" section to define the scope of the visual interface:
- **Survey Section:** Include questions on:
    - Tech stack/Performance constraints.
    - Preferred visual style (e.g., Fluent, Glassmorphism, Material).
    - Must-have widgets (System Tray, App Launcher, Taskbar).
    - Layout/Grid preferences.
    - Multi-monitor/Screen setup.
- **Wishes Section:** Categorize by Core Priorities, Visual Design, Functional Requirements, and Usability Notes.

### 2. Dependency Configuration (`requirements.txt`)
When building KDE/QML-inspired interfaces, ensure the environment is pinned for necessary Qt modules:
```text
PyQt6>=6.6.0
PyQt6-Qt6>=6.6.0
```
This ensures compatibility with `QQmlApplicationEngine` and modern QML types like `SystemTrayIcon` or `Quick Controls 2`.

### 3. Verification Workflow
Maintain a validation script structure:
1. `test_main_application_loads`: Validates the Python entry point.
2. `test_qml_engine_loads`: Confirms the QML engine can parse the UI files.
3. `test_resources_exist`: Ensures icons/assets defined in the QML are present.

## Pitfalls & Troubleshooting
- **Dependency Issues:** Always pin `PyQt6-Qt6` specifically, as standard `PyQt6` may omit some Qt-QML plugins depending on the distribution.
- **QML Syntax:** Use a linter or perform a silent engine load test early in the build to catch syntax errors in QML files, which often fail silently during runtime without specific `QQmlError` logging.
- **Desktop Consistency:** When building interfaces intended to look like KDE, ensure styling aligns with the current `Kvantum` or `Breeze` themes by checking system environment variables before rendering the window.
