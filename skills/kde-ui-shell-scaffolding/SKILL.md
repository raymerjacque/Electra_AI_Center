---
name: kde-ui-shell-scaffolding
description: Generates the initial project structure and boilerplate for creating a custom desktop environment shell using Python (PyQt6) and QML.
triggers: ["create desktop environment", "build custom DE shell", "qt desktop shell scaffolding", "qml desktop ui setup"]
---

# KDE UI Shell Scaffolding

## Overview
This skill automates the creation of a baseline project structure for developing a custom desktop shell or environment component using Python (PyQt6/PySide6) and QML. It provides the essential files for a main system loop, a transparent QML overlay, and project dependency tracking, allowing for rapid UI prototyping similar to modern KDE Plasma components.

## Proven Procedure
1. Initialize the project directory.
2. Create `requirements.txt` with core dependencies:
   ```text
   PyQt6
   PyQt6-QML
   ```
3. Generate `main.py` using a frameless, transparent window approach for the shell overlay:
   ```python
   import sys
   from PyQt6.QtWidgets import QApplication
   from PyQt6.QtQuick import QQuickView
   from PyQt6.QtCore import QUrl, Qt

   app = QApplication(sys.argv)
   view = QQuickView()
   view.setFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
   view.setColor(Qt.GlobalColor.transparent)
   view.setSource(QUrl("main.qml"))
   view.show()
   sys.exit(app.exec())
   ```
4. Define `main.qml` with the desired design system (e.g., Blur effects, Acrylic material).

## Pitfalls & Troubleshooting
- **Transparency:** Always ensure `view.setColor(Qt.GlobalColor.transparent)` is called on the view, otherwise, the underlying window color will be opaque white/black.
- **Window Management:** If building a full DE, ensure the shell ignores standard window management by setting appropriate `Qt.WindowType` flags (e.g., `Desktop` or `BypassWindowManagerHint`).
- **Performance:** For high-performance rendering, avoid heavy Python logic in the main loop; offload calculations to separate threads or C++ extensions if necessary.
