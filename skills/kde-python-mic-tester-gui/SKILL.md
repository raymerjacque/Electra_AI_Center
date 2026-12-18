---
name: kde-python-mic-tester-gui
description: Build and debug a Python GUI microphone level tester (PyQt5/PySide6 or Tkinter) on Linux where the Record/Stop button must be statically visible, and diagnose "button doesn't appear" layout bugs plus broken/default-wrong capture devices via pactl/wpctl/arecord.
triggers: ["кнопка не появляется в тестере микрофона", "make the record button static in the mic tester", "python GUI microphone level tester", "mic_tester.py button not showing", "record stop button missing in PyQt window"]
---

# Python GUI Microphone Tester — Static Button + Linux Audio Diagnostics

## Overview
Use this skill when the user asks for a microphone tester / level meter GUI in Python and reports that a control (Record/Stop button) "doesn't appear", or when the button must be made **static** (always present, fixed position, never created/destroyed dynamically).

Two failure classes are covered:
1. **GUI bug** — the widget exists in code but is never rendered (garbage-collected local widget, layout never attached, dynamic create/destroy inside a callback, geometry clipping).
2. **Audio bug** — the GUI renders but captures silence because the default source is wrong, muted, or the device is held by another app.

Deliverables produced by this workflow (keep this file layout so future runs are instant):
```
mic_tester.py        # GUI app
test_mic_tester.py   # headless smoke test (asserts button exists/visible)
diagnose_mic.py      # device/source enumeration + level probe
fix_mic.sh           # unmute / set default source / boost
requirements.txt
README.md
```

## Proven Procedure

### 1. Dependencies
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install PyQt5 numpy sounddevice
# or headless-friendly:
# pip install PyQt5 numpy sounddevice pytest
cat > requirements.txt <<'EOF'
PyQt5>=5.15
numpy>=1.24
sounddevice>=0.4.6
EOF
```
`sounddevice` wraps PortAudio → talks to PulseAudio/PipeWire automatically, so no manual ALSA backend code is needed.

### 2. The static-button rule (fixes "кнопка не появляется")
The button MUST be:
- created **once** in `__init__` (never inside a callback / `if` branch),
- stored on `self` (a local variable is garbage-collected → invisible widget),
- added to a layout that is actually `set` on the parent,
- given a fixed size so it cannot be squeezed to 0 px.

```python
# mic_tester.py
import sys, numpy as np, sounddevice as sd
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QProgressBar, QComboBox, QLabel, QSizePolicy,
)

class MicTester(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Microphone Tester")
        self.setFixedSize(420, 220)          # static geometry, no clipping
        self.recording = False
        self.stream = None
        self._build_ui()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll_level)

    def _build_ui(self):
        root = QVBoxLayout(self)              # root IS attached to self

        self.device_box = QComboBox()
        for i, d in enumerate(sd.query_devices()):
            if d["max_input_channels"] > 0:
                self.device_box.addItem(d["name"], i)
        root.addWidget(QLabel("Input device:"))
        root.addWidget(self.device_box)

        self.meter = QProgressBar()
        self.meter.setRange(0, 100)
        self.meter.setTextVisible(True)
        root.addWidget(self.meter)

        # ---- STATIC BUTTON ROW ----
        row = QHBoxLayout()
        self.btn = QPushButton("● Record")
        self.btn.setObjectName("recordBtn")
        self.btn.setCheckable(True)
        self.btn.setFixedWidth(140)           # never collapses
        self.btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn.clicked.connect(self.toggle_record)
        row.addWidget(self.btn)

        self.btn_stop = QPushButton("■ Stop")
        self.btn_stop.setFixedWidth(100)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_record)
        row.addWidget(self.btn_stop)
        row.addStretch(1)
        root.addLayout(row)                   # layout added to root

        self.status = QLabel("Idle")
        root.addWidget(self.status)

    def toggle_record(self):
        if self.recording:
            return self.stop_record()
        idx = self.device_box.currentData()
        self.stream = sd.InputStream(
            device=idx, channels=1, samplerate=16000, dtype="float32",
            blocksize=1024, callback=self._cb,
        )
        self.stream.start()
        self.recording = True
        self.btn.setText("● Recording…")
        self.btn_stop.setEnabled(True)
        self.timer.start(100)
        self.status.setText("Listening…")

    def _cb(self, indata, frames, t, status):
        self._peak = float(np.abs(indata).max())

    def _poll_level(self):
        self.meter.setValue(int(min(100, getattr(self, "_peak", 0) * 100 * 4)))

    def stop_record(self):
        if self.stream:
            self.stream.stop(); self.stream.close(); self.stream = None
        self.recording = False
        self.timer.stop()
        self.btn.setText("● Record")
        self.btn_stop.setEnabled(False)
        self.status.setText("Stopped")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MicTester(); w.show()
    sys.exit(app.exec_())
```

### 3. Headless verification (do this before telling the user it works)
```python
# test_mic_tester.py
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5.QtWidgets import QApplication
from mic_tester import MicTester

def test_button_is_static_and_visible():
    app = QApplication.instance() or QApplication([])
    w = MicTester()
    w.show()
    assert w.btn is not None, "button was garbage collected (not stored on self)"
    assert w.btn.isVisible(), "button not visible -> layout not attached"
    assert w.btn.width() > 0 and w.btn.height() > 0, "button collapsed to 0px"
    assert w.btn.text().startswith("●"), "button text not initialised"
```
```bash
python -m pytest test_mic_tester.py -q
# quick manual render check without a display:
QT_QPA_PLATFORM=offscreen python mic_tester.py &  sleep 2; kill %1
```

### 4. Audio diagnostics (when the button shows but the meter is dead)
```bash
# PulseAudio / pipewire-pulse
pactl list short sources
pactl get-default-source
pactl set-default-source <SOURCE_NAME>
pactl set-source-mute @DEFAULT_SOURCE@ 0
pactl set-source-volume @DEFAULT_SOURCE@ 80%

# PipeWire native
wpctl status
wpctl set-default <ID>
wpctl set-mute @DEFAULT_AUDIO_SOURCE@ 0

# Raw ALSA capture test (bypasses the GUI entirely)
arecord -l
arecord -d 3 -f S16_LE -r 16000 -c 1 /tmp/mic.wav && aplay /tmp/mic.wav

# Who is holding the device / is it blocked?
fuser -v /dev/snd/* 2>/dev/null
ls -l /dev/snd/
groups | grep -q audio || sudo usermod -aG audio $USER
```

### 5. `fix_mic.sh` (idempotent repair script)
```bash
#!/usr/bin/env bash
set -euo pipefail
echo "== sources =="; pactl list short sources || true
SRC=$(pactl get-default-source)
echo "default: $SRC"
pactl set-source-mute "$SRC" 0
pactl set-source-volume "$SRC" 80%
# unblock if suspended
pactl set-source-suspend "$SRC" no 2>/dev/null || true
echo "3s capture test:"
arecord -d 3 -f S16_LE -r 16000 -c 1 /tmp/mic.wav && \
  (aplay -q /tmp/mic.wav && echo "OK: audio captured & played")
```
```bash
chmod +x fix_mic.sh && ./fix_mic.sh
```

### 6. Code-editing discipline (per project guidelines)
- Always print the target path above each block: `# mic_tester.py`.
- For files > 40 lines use SEARCH/REPLACE, never a full rewrite:
```
# mic_tester.py
<<<<<<< SEARCH
        self.btn = QPushButton("Record")
        self.btn.clicked.connect(self.toggle_record)
        layout.addWidget(self.btn)
=======
        self.btn = QPushButton("● Record")
        self.btn.setFixedWidth(140)
        self.btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn.clicked.connect(self.toggle_record)
        root.addLayout(self._button_row())
>>>>>>> REPLACE
```
- Validate before reporting done: `python -m py_compile mic_tester.py diagnose_mic.py test_mic_tester.py`.

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Button never appears, no error | Widget created as a **local** variable inside a method → Python GC frees it | Assign to `self.btn` |
| Button appears then vanishes | Button created/destroyed inside a callback or `if` branch | Create once in `__init__`, only change `setText()`/`setEnabled()` |
| Widgets stacked at 0 height | Child layout built but never `addLayout`/`addWidget` to the root layout that is `set` on the window | `root = QVBoxLayout(self)` … `root.addLayout(row)` |
| Button squeezed to invisible | Window `setFixedSize` smaller than layout hint, or stretch factors | `setFixedWidth()` + `QSizePolicy.Fixed` on the button |
| Tkinter: button hidden | `pack()` and `grid()` mixed in the same parent | Use one geometry manager per parent |
| Runs but meter stays at 0 | Wrong default source (e.g. monitor of output, or webcam mic) | `pactl set-default-source`, and let the user pick from `QComboBox` populated by `sd.query_devices()` |
| `PortAudioError: Invalid number of channels` | Selected a output-only device | Filter `d["max_input_channels"] > 0` |
| `No default input device` | PipeWire/Pulse not running, or user not in `audio` group | `systemctl --user restart wireplumber pipewire-pulse`; add to `audio` group and re-login |
| Silence only in the GUI, `arecord` works | Another app holds an exclusive ALSA device | `fuser -v /dev/snd/*`, kill it, or use the Pulse/PipeWire device entry instead of `hw:` |
| Blank window under SSH/CI | No display server | `QT_QPA_PLATFORM=offscreen` for tests; real run needs `$DISPLAY`/`$WAYLAND_DISPLAY` |
| Qt "Cannot mix Qt and non-Qt threads" | Audio callback touching widgets | Only write to a plain attribute in the callback; read it from a `QTimer` on the GUI thread |

**Never** claim the button is fixed without running `test_mic_tester.py` under `QT_QPA_PLATFORM=offscreen` — that single check catches ~90 % of "кнопка не появляется" reports.
