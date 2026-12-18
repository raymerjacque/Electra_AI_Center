---
name: kde-pipewire-mic-fix-and-tkinter-mic-tester
description: Use when a Linux microphone "doesn't work" and needs real, verifiable fixes (PulseAudio/PipeWire default source, unmute, capture gain, permissions) and/or when building a tkinter + sounddevice GUI mic tester with a live VU meter, WAV recording and pytest coverage.
triggers: ["fix microphone not working linux", "pactl set default source pulseaudio pipewire", "tkinter sounddevice VU meter mic tester", "record wav python sounddevice numpy", "pytest skipif hardware audio integration test", "mic_tester.py GUI"]
---

# PipeWire/PulseAudio Mic Fix + Tkinter GUI Mic Tester

## Overview

Two recurring, non-trivial jobs that are almost always solved by trial-and-error the first time:

1. **Diagnosing and actually fixing a dead microphone** on PipeWire/PulseAudio systems — the real cause is almost always one of: wrong default source, muted source, 0 % capture gain, wrong card profile (no *Input* profile), hardware capture switch in `amixer`, or a missing `pipewire-pulse` compat layer. Generic "check your settings" advice does not fix it; you need `pactl`/`wpctl`/`amixer` commands plus a script that applies them.
2. **Building a GUI mic tester** (`tkinter` + `sounddevice` + `numpy`) where the VU meter must be **live from launch** (stream opened at startup, not only during recording), playback must not freeze the Tk mainloop, and hardware-dependent tests must be marked so CI doesn't fail.

Invoke this skill for any "fix my mic", "record to WAV in Python", "live level meter in tkinter", or "make audio tests CI-safe" request.

## Proven Procedure

### Part 1 — Diagnostics (run and quote the real output)

```bash
# 1. Which server is actually running? (PulseAudio vs PipeWire changes the commands)
pactl info | grep -E "Server Name|Default Source|Default Sink"
# "Server Name: PulseAudio (on PipeWire 1.x.y)"  -> PipeWire, wpctl also works

# 2. Enumerate sources and their state
pactl list short sources
pactl list sources | grep -E "^\t(Name|Mute|Volume|State|Active Port):"

# 3. PipeWire-native view (IDs, not names)
wpctl status
wpctl inspect @DEFAULT_SOURCE@ | grep -E "node.name|node.muted|ChannelVolumes"

# 4. Permissions / session
id -nG                       # must contain the login user; PipeWire is per-session
ls -l /dev/snd/              # pcm*, controlC*, seq
echo $XDG_RUNTIME_DIR $XDG_SESSION_TYPE
# NEVER run pactl/wpctl with sudo -> no session bus, "Connection refused"

# 5. Hardware capture switches (frequently the actual culprit)
amixer -c 0 sget Capture
amixer -c 0 sget 'Internal Mic Boost' 2>/dev/null
alsamixer -c 0               # press 'M' on Capture / 'Space' on Input Source

# 6. Card profile — a card with no "input:*" profile has NO working mic
pactl list cards short
pactl list cards | grep -A3 "Active Profile"

# 7. Is something else holding the mic?
pactl list source-outputs short

# 8. Real end-to-end recording test (proof, not theory)
parec --raw --file-format=wav /tmp/mic_test.wav & sleep 5; kill %1
# or: arecord -d 5 -f S16_LE -r 48000 -c 1 /tmp/mic_test.wav && aplay /tmp/mic_test.wav
file /tmp/mic_test.wav && soxi /tmp/mic_test.wav 2>/dev/null || ffprobe /tmp/mic_test.wav
```

### Part 2 — `fix_mic.sh` (idempotent, prints before/after)

```bash
#!/usr/bin/env bash
# fix_mic.sh — force a working default input source on PulseAudio/PipeWire
set -euo pipefail

TARGET="${1:-}"   # optional: explicit source name substring

# 1) pick source
if [[ -z "$TARGET" ]]; then
  TARGET=$(pactl list short sources | grep -vE "\.monitor$" | awk 'NR==1{print $2}')
fi
echo "Chosen source: $TARGET"

# 2) make it default (PulseAudio syntax works on PipeWire too)
pactl set-default-source "$TARGET"

# 3) unmute + set gain (index form is safest across versions)
IDX=$(pactl list short sources | awk -v n="$TARGET" '$2==n{print $1; exit}')
pactl set-source-mute   "$IDX" 0
pactl set-source-volume "$IDX" 80%
pactl suspend-source    "$IDX" 0        # PipeWire may idle-suspend the device

# 4) hardware capture switch
amixer -c 0 sset Capture 100% unmute >/dev/null 2>&1 || true

# 5) verify
pactl info | grep "Default Source"
pactl list sources | grep -A2 "Name: $TARGET" | grep -E "Mute|Volume|State"
```

PipeWire-only equivalents: `wpctl set-default <ID>`, `wpctl set-mute @DEFAULT_SOURCE@ 0`, `wpctl set-volume @DEFAULT_SOURCE@ 0.8`.
Enable an input profile if needed: `pactl set-card-profile <card> input:analog-stereo` (or `profpro:input:analog-stereo`).

### Part 3 — `mic_tester.py` architecture (the parts that always break)

```python
# mic_tester.py
import numpy as np, sounddevice as sd, wave, threading, queue, tkinter as tk
from tkinter import ttk

FS = 48000
CH = 1

def float_to_int16(x: np.ndarray) -> np.ndarray:
    return (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16)   # clip = no wrap-around

def compute_rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if x.size else 0.0

def rms_to_dbfs(rms: float) -> float:
    return 20.0 * np.log10(max(rms, 1e-9) / 32767.0)            # guard log10(0)
```

Key rules learned:

* **Open the stream at startup**, not on "Record":
  `self.stream = sd.InputStream(samplerate=FS, channels=CH, dtype='float32', device=idx, callback=self._cb, blocked=False)` then `.start()`.
* The callback only does `self.q.put(indata.copy())` — **no numpy math, no Tk calls inside the audio callback**.
* A `root.after(50, self._tick)` loop drains the queue, computes RMS/peak, redraws the meter. Wrap the body in `try/except` — an exception inside `after()` kills the UI silently.
* **Never call `sd.play()` / `sd.wait()` on the main thread.** Playback goes to a daemon thread:
  ```python
  threading.Thread(target=self._play, args=(data, FS), daemon=True).start()
  def _play(self, d, sr):
      try: sd.play(d, sr); sd.wait()
      except Exception as e: self.log(f"playback error: {e}")
  ```
* Device list: `[i for i,d in enumerate(sd.query_devices()) if d['max_input_channels'] > 0]`, refreshed by a "⟳" button **and** on a 5 s timer (USB mics hot-plug and PortAudio indices shift). Rebuild the stream on device change: `stop() → close() → new InputStream`.
* `root.protocol("WM_DELETE_WINDOW", self.on_close)` → `stream.stop(); stream.close(); root.destroy()`.
* WAV write: `wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(FS); wf.writeframes(float_to_int16(np.concatenate(buf)).tobytes())`.
* Wrap `sd.InputStream(...)` in `try/except sd.PortAudioError` and show a readable message — "Invalid device" / "Device unavailable" is the #1 runtime error.

### Part 4 — `test_mic_tester.py` (CI-safe)

```python
# test_mic_tester.py
import numpy as np, pytest
mic = pytest.importorskip("mic_tester")

def test_int16_roundtrip():
    x = np.array([0.0, 1.0, -1.0, 0.5], dtype=np.float32)
    assert mic.float_to_int16(x).dtype == np.int16
    assert mic.float_to_int16(np.array([2.0, -2.0]))[0] == 32767   # clipped

def test_rms_and_db():
    assert mic.compute_rms(np.zeros(10, dtype=np.float32)) == 0.0
    assert mic.rms_to_dbfs(0.0) < -100          # no ZeroDivisionError
    assert abs(mic.rms_to_dbfs(32767.0) - 0.0) < 1e-6

@pytest.mark.integration
@pytest.mark.skipif(not any(d['max_input_channels'] > 0 for d in mic.sd.query_devices()),
                    reason="no capture device present")
def test_real_record():
    ...
```

Register markers in `pytest.ini` (`markers = integration: requires real audio hardware`) to silence `PytestUnknownMarkWarning`. Any GUI test must be `pytest.importorskip("tkinter")` + `try: ... finally: root.destroy()`.

### Part 5 — `requirements.txt` + verification

```
numpy>=1.24
sounddevice>=0.4.6
pytest>=7.0
```
(`sudo apt install libportaudio2 python3-tk` on Debian/Makulu if `import tkinter` or PortAudio fails.)

```bash
python -m py_compile mic_tester.py diagnose_mic.py test_mic_tester.py && echo COMPILE_OK
pytest -q -m "not integration"        # unit tests only, CI-safe
pytest -q                             # full run; integration auto-skips without a mic
```

## Pitfalls & Troubleshooting

| Symptom | Cause / Fix |
|---|---|
| `Connection refused` from `pactl`/`wpctl` | Ran with `sudo` or over SSH without the session bus. Run as the desktop user; `export XDG_RUNTIME_DIR=/run/user/$(id -u)`. |
| `pactl` works but no mic ever appears | `pipewire-pulse` not installed → `sudo apt install pipewire-pulse wireplumber && systemctl --user restart pipewire wireplumber`. |
| Source exists but silent | Source is muted (`pactl set-source-mute IDX 0`) or volume 0 % (`pactl set-source-volume IDX 80%`), or `amixer sset Capture 100% unmute`. |
| `State: IDLE` / `SUSPENDED` forever | `pactl suspend-source IDX 0`; on PipeWire check `wpctl set-mute @DEFAULT_SOURCE@ 0`. |
| No input devices at all | Card profile has no input: `pactl set-card-profile <card> input:analog-stereo`. |
| Tk window freezes while playing WAV | `sd.play()`/`sd.wait()` on the main thread — move to a daemon thread. |
| VU meter dead until "Record" pressed | Stream was only opened for recording; open an `InputStream` at startup with a callback. |
| UI stops updating after a while | Exception inside an `after()` callback — wrap the tick body in `try/except`. |
| Distorted / crackling WAV | Missing `np.clip(x,-1,1)` before `*32767` → int16 wrap-around. |
| `-126 dB` / `-inf` in the meter | `log10(0)`; clamp with `max(rms, 1e-9)`. |
| Device list wrong after plugging a USB mic | PortAudio indices shift; re-run `sd.query_devices()` and rebuild the stream. |
| `pytest` fails in CI | Hardware test not marked — add `@pytest.mark.integration` + `skipif` on `max_input_channels > 0`. |
| `No module named _tkinter` | `sudo apt install python3-tk`. |

**Guideline compliance:** always print the file path at the top of each code block, use SEARCH/REPLACE (or unified diff) for existing files > 40 lines instead of rewriting them, and finish by pasting the *actual* `py_compile` and `pytest -q` output (or an explicit reason the tests were skipped).
