---
name: kde-pipewire-mic-capture-fix
description: Use when a microphone records silence or "the mic doesn't work" on PipeWire/PulseAudio + ALSA systems, and when building a GUI mic-recording tester. Covers the non-obvious amixer↔pactl ordering conflict that silently reverts capture levels, ALSA card-number extraction, and verification via `pactl -f json`.
triggers: ["не работает микрофон", "microphone records silence linux", "fix mic capture level pipewire", "pactl set-source-volume not applying", "GUI microphone test recorder python", "amixer Capture 100% keeps resetting"]
---

# PipeWire/PulseAudio Microphone Capture Fix + GUI Mic Tester

## Overview

Two related jobs:

1. **Repair a non-working microphone** on a PipeWire (or PulseAudio) system where the ALSA capture control is muted / at 0% / on the wrong input source. The hard part is *not* finding the control — it is that `amixer` and `pactl` fight each other and the last command silently wins, so a "fixed" script reverts itself seconds later.
2. **Build a small GUI app** that records from the (now fixed) microphone, plays it back, and shows the real device/source state.

Invoke this whenever a user reports "mic doesn't work / no sound from microphone / запись с микрофона тишина" on Linux, or asks for a mic-testing utility.

## Proven Procedure

### 1. Diagnose (always gather this first)

```bash
# ALSA cards and their short names
cat /proc/asound/cards
arecord -l

# PulseAudio/PipeWire sources with mute + volume in machine-readable form
pactl -f json list sources | jq '.[] | {name, state, mute, active_port,
    volume: .volume.values, props: {card: .properties["alsa.card"],
    dev: .properties["device.alias"], desc: .properties["node.description"]}}'

# Raw ALSA capture controls for a card (replace N with card number)
amixer -c N sget Capture
amixer -c N scontents | grep -iE 'capture|mic|boost|input'
```

Key facts learned:
- A PulseAudio/PipeWire **source** carries the property `alsa.card` = the ALSA card number. This is the *only* reliable link between a GUI device name and `amixer -c N`.
- `pactl -f json` gives `mute` and `value_percent` — use it for verification instead of guessing.

### 2. Extract the ALSA card number from a device name

Never match devices by substring (`if "Internal Mic" in name`). That comparison silently never fires. Extract the card index instead:

```python
import re, json, subprocess

def alsa_card_of_source(src_name: str) -> int | None:
    """Map a pactl source name -> ALSA card number via the alsa.card property."""
    data = json.loads(subprocess.check_output(
        ["pactl", "-f", "json", "list", "sources"]))
    for s in data:
        if s["name"] == src_name:
            card = s.get("properties", {}).get("alsa.card")
            return int(card) if card and card.isdigit() else None
    # fallback: parse "hw:N" style aliases
    m = re.search(r"hw:(\d+)", src_name)
    return int(m.group(1)) if m else None
```

### 3. Apply the fix — ORDER MATTERS

The verified working order is **amixer first, then pactl**:

```bash
CARD=$(pactl -f json list sources | jq -r '.[] | select(.name=="<SOURCE>") | .properties["alsa.card"]')

# 1) ALSA-level: unmute + raise the hardware capture control
amixer -c "$CARD" sset Capture 80% unmute
#    (some codecs: "Internal Mic Boost", "Mic Boost", "Input Source", "Capture")

sleep 0.5   # let PipeWire sync the ALSA control into the source volume

# 2) PulseAudio/PipeWire-level: pick source, unmute, set volume
pactl set-default-source "<SOURCE>"
pactl set-source-mute   "<SOURCE>" 0
pactl set-source-volume "<SOURCE>" 80%
```

Python equivalent (`apply_to_system`):

```python
def apply_to_system(self, source: str, card: int, percent: int = 80) -> None:
    subprocess.run(["amixer", "-c", str(card), "sset", "Capture",
                    f"{percent}%", "unmute"], check=False)
    time.sleep(0.5)
    for cmd in (["pactl", "set-default-source", source],
                ["pactl", "set-source-mute", source, "0"],
                ["pactl", "set-source-volume", source, f"{percent}%"]):
        subprocess.run(cmd, check=False)
```

### 4. Verify (do not trust the command exit code)

```bash
pactl -f json list sources | jq '.[] | select(.name=="<SOURCE>")
    | {mute, active_port, volume: .volume.values,
       default: .properties["node.name"]}'
amixer -c "$CARD" sget Capture
```

Read `mute` and `value_percent` back from JSON and display them in the UI — that is what proves the fix stuck.

### 5. GUI mic tester (minimal, working)

Prefer `tkinter` (always present) + `sounddevice`/`soundfile`, or PyQt5/PySide6 if already installed. Skeleton that was verified:

```python
# mic_tester.py
import tkinter as tk, threading, queue, numpy as np, sounddevice as sd, soundfile as sf

class MicTester:
    def __init__(self, root):
        self.q = queue.Queue()
        self.rec = None
        tk.Button(root, text="Record", command=self.start).pack()
        tk.Button(root, text="Stop",   command=self.stop).pack()
        tk.Button(root, text="Play",   command=self.play).pack()
        self.status = tk.Label(root, text="idle"); self.status.pack()

    def start(self):
        self.rec = sd.rec(int(5*16000), samplerate=16000, channels=1,
                          dtype='float32', callback=self._cb)

    def _cb(self, indata, frames, t, status):
        self.q.put(indata.copy())
        self.status.config(text=f"peak={np.abs(indata).max():.3f}")

    def stop(self):
        sd.stop()
        sf.write("mic_test.wav", np.concatenate(list(self.q.queue)), 16000)

    def play(self):
        threading.Thread(target=lambda: sd.play(*sf.read("mic_test.wav")),
                         daemon=True).start()
```

Run with:
```bash
python3 -m venv ~/.venvs/mictest && . ~/.venvs/mictest/bin/activate
pip install sounddevice soundfile numpy
python mic_tester.py
```

## Pitfalls & Troubleshooting

- **THE main bug — "the profile/level doesn't apply":** `amixer -c N sset Capture 80%` makes PipeWire re-sync the ALSA control into the source volume, **overwriting** a `pactl set-source-volume` you already issued. Always run `amixer` → `sleep 0.5` → `pactl`. If you do it the other way round the mic stays at 0% and the script looks like it succeeded.
- **`amixer` with a source name instead of a card number** → `ALSA lib ... Unknown card`. `amixer` takes `-c <card-number>` (or `-c default`), never a PulseAudio source name.
- **Substring device matching never fires** → the fix silently does nothing. Use the `alsa.card` property / `hw:N` regex as shown.
- **`set-source-volume` units:** plain `80` is interpreted as a raw fraction-ish value on some builds; always pass `80%`. Relative changes need `+5%` / `-5%`.
- **Mute is separate from volume:** a source can be at 100% and still `mute: true`. Always `set-source-mute <src> 0`.
- **Wrong input port:** multi-pin codecs need `pactl set-source-port <src> input:analog-stereo` (or `input:mic`, `input:front-mic`). Check `active_port` in the JSON dump.
- **Control names differ per codec:** `Capture`, `Mic`, `Internal Mic Boost`, `Mic Boost Capacity`, `Input Source`. Enumerate with `amixer -c N scontents` before hard-coding.
- **Exclusive access / wrong default:** if another app holds the device, `pactl set-default-source` alone won't help; check `pactl list source-outputs`.
- **Don't delete helper methods while refactoring** — a `_update_labels` method was removed during a rewrite and broke the UI; re-add and re-run a syntax/import check (`python3 -m py_compile mic_tester.py`) before declaring done.
- **KDE Plasma note:** `plasma-pa` (Volume Control) caches source state; after a scripted fix, reopen it or run `systemctl --user restart wireplumber pipewire` if the UI still shows the old level.
