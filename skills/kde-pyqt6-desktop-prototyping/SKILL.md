---
name: kde-pyqt6-desktop-prototyping
description: Provides the standard architecture and boilerplate for developing custom desktop components or environment prototypes using Python, PyQt6, and QML.
triggers: ["create desktop environment", "build desktop widget", "pyqt6 desktop prototype", "custom shell development"]
---

# KDE/PyQt6 Desktop Prototyping

## Overview
This skill provides a standardized workflow for prototyping desktop-grade interfaces or shell components (panels, docks, widgets) using Python for backend logic and QML for hardware-accelerated UI rendering. This is ideal for developers creating custom environment extensions or standalone desktop widgets.

## Proven Procedure

### 1. Project Initialization
Set up the standard environment for a desktop prototype:
```bash
# Required dependencies
pip install PyQt6 pytest
```

### 2. Core Architecture
Ensure the following structure is maintained for high-performance rendering:

**main.py** (Entry Point):
```python
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine

def main():
    app = QApplication(sys.argv)
    engine = QQmlApplicationEngine()
    engine.load("main.qml")
    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

**main.qml** (UI Layer):
```qml
import QtQuick
import QtQuick.Controls

ApplicationWindow {
    visible: true
    width: 1280; height: 720
    title: "Desktop Prototype"
    
    // Bottom Panel Example
    Rectangle {
        anchors.bottom: parent.bottom
        width: parent.width; height: 40
        color: "#222222"
        opacity: 0.9
        
        Text {
            anchors.centerIn: parent
            text: "Taskbar Placeholder"
            color: "white"
        }
    }
}
```

### 3. Validation
Always run the test suite to ensure the UI engine initializes correctly:
```bash
pytest test_main.py
```

## Pitfalls & Troubleshooting
- **Rendering Issues**: Ensure the GPU drivers (ROCm/Mesa) are properly loaded, as QML relies on OpenGL/Vulkan. Use `QSG_RENDER_LOOP=basic` if the UI flickering occurs in virtualized environments.
- **Window Management**: If the prototype needs to act as a shell, you must integrate with `kwin` or use the `QtWayland` compositor module, which adds significant complexity to the `main.py` entry point.
- **Dependency Conflicts**: Always use a virtual environment (`venv`) to avoid conflicts with system-wide Python libraries utilized by the actual KDE Plasma installation.
