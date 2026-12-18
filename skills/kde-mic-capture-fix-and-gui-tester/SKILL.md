---
name: kde-mic-capture-fix-and-gui-tester
description: Use when a user reports "microphone doesn't work / no sound from mic" on MakuluLinux (ALSA + PulseAudio/PipeWire) and/or asks for a small GUI app to test microphone recording. Provides a proven diagnostic→fix chain plus a ready-to-run Tkinter/PyQt5 level-meter mic tester.
triggers: ["не работает микрофон", "микрофон не пишет звук", "microphone not working fix", "test microphone GUI app", "запись микрофона тест программа", "mic level meter python"]
---

# Microphone Capture Fix + GUI Mic Tester

## Overview
Two-part skill:

1. **Fix "mic doesn't work"** — a deterministic diagnostic chain for ALSA / PulseAudio / PipeWire on MakuluLinux (KDE Plasma host, but DE-agnostic backend work). 90 % of "broken mic" cases are: muted/disabled *capture* control in ALSA, wrong input source selected, wrong default source in PulseAudio/PipeWire, or a suspended/stale `wireplumber`/`pipewire-pulse` user service.
2. **Build a GUI mic tester** — a small Tkinter (stdlib-only fallback) or PyQt5 + `sounddevice` live level meter + WAV recorder, so the user can *verify* the fix visually.

Invoke when the user says the mic is dead, records silence, or wants a mic test/recording utility.

---

## Proven Procedure

### Phase 0 — Fast triage (run all, read all output before changing anything)

```bash
# 1. Which audio stack is actually running?
pactl info | grep -E 'Server Name|Default Source|Default Sink'
wpctl status 2>/dev/null | head -40          # PipeWire
pactl list short sources                     # PulseAudio/PipeWire sources

# 2. Hardware capture devices the kernel sees
arecord -l
cat /proc/asound/cards

# 3. Is a capture control muted / zeroed?
amixer -c 0 scontrols
amixer -c 0 contents | grep -iE -A3 'Capture|Mic|Boost|Input Source'

# 4. Is anything holding the device?
sudo fuser -v /dev/snd/* 2>/dev/null
```

### Phase 1 — Apply the fix (in this order, stop at the first that works)

**A. Unmute / raise ALSA capture path (most common cause)**
```bash
amixer -c 0 sset Capture 80% unmute
amixer -c 0 sset Mic 80% unmute            # if present
amixer -c 0 sset 'Internal Mic Boost' 1 unmute   # if present
amixer -c 0 sset 'Input Source' 'Internal Mic'   # select correct jack
alsactl store                               # PERSIST — otherwise it resets on reboot
```
Interactive equivalent: `alsamixer` → **F4** (Capture view) → `Space` to unmute (MM → OO), ↑ to raise, **F6** to pick the right sound card.

**B. Fix the PulseAudio/PipeWire default source & mute state**
```bash
SRC=$(pactl list short sources | grep -v '\.monitor' | awk 'NR==1{print $2}')
pactl set-default-source "$SRC"
pactl set-source-mute "$SRC" 0
pactl set-source-volume "$SRC" 80%
```

**C. Restart the user audio services (PipeWire) / kill stale Pulse**
```bash
systemctl --user restart wireplumber pipewire pipewire-pulse 2>/dev/null
# or, for a pure PulseAudio system:
pulseaudio -k && sleep 1 && pulseaudio --start
```

**D. Verify with a raw loopback capture (no GUI needed)**
```bash
arecord -f cd -d 5 -D default test.wav && aplay test.wav
# headless check — non-zero RMS means the mic is alive:
arecord -q -f S16_LE -r 16000 -c 1 -d 3 -t raw /dev/null 2>&1 | true
parec --record -d "$SRC" | head -c 200000 > /tmp/mic.raw && \
  python3 -c "import audioop,sys;d=open('/tmp/mic.raw','rb').read();print('RMS',audioop.rms(d,2))"
```
RMS ≈ 0 → hardware/driver problem (go to E). RMS > few hundred → mic works, the *app* was picking the wrong device.

**E. Driver / permissions / privacy**
```bash
dmesg | grep -iE 'snd|hda|sof' | tail -30
groups | grep -q audio || sudo usermod -aG audio,pulse,pulse-access "$USER"   # re-login!
lsmod | grep -E 'snd_hda_intel|snd_sof'
# Intel SOF / newer laptops often need:
echo 'options snd-hda-intel model=dell-m6-amic' | sudo tee /etc/modprobe.d/alsa-mic.conf
sudo update-initramfs -u && sudo reboot
```
KDE Plasma extras: check **System Settings → Sound → Capture** (plasma-pa) and install `pavucontrol` → *Recording* tab to see if a specific app stream is muted.

### Phase 2 — GUI mic tester (write this file, then validate)

`mic_tester.py` — **PyQt5 version** (preferred, smooth meter):

```python
#!/usr/bin/env python3
# mic_tester.py  —  GUI microphone level meter + WAV recorder
import sys, wave, datetime
import numpy as np
import sounddevice as sd
from PyQt5 import QtCore, QtWidgets

RATE, CH = 16000, 1

class MicTester(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Microphone Tester")
        self.resize(460, 260)
        self.frames, self.recording = [], False
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(50)

        lay = QtWidgets.QVBoxLayout(self)
        self.dev = QtWidgets.QComboBox(); lay.addWidget(self.dev)
        self.bar = QtWidgets.QProgressBar(); self.bar.setRange(0, 100); self.bar.setTextVisible(False)
        self.bar.setFixedHeight(26); lay.addWidget(self.bar)
        self.lbl = QtWidgets.QLabel("Level: --"); lay.addWidget(self.lbl)
        row = QtWidgets.QHBoxLayout()
        self.btn = QtWidgets.QPushButton("● Record"); row.addWidget(self.btn)
        self.save = QtWidgets.QPushButton("Save WAV"); self.save.setEnabled(False); row.addWidget(self.save)
        lay.addLayout(row)
        self.status = QtWidgets.QLabel(""); lay.addWidget(self.status)

        self.btn.clicked.connect(self.toggle)
        self.save.clicked.connect(self.dump)
        self.refresh()

    def refresh(self):
        self.dev.clear()
        for i, d in enumerate(sd.query_devices()):
            if d['max_input_channels'] > 0:
                self.dev.addItem(f"[{i}] {d['name']}", i)

    def toggle(self):
        self.recording = not self.recording
        self.btn.setText("■ Stop" if self.recording else "● Record")
        if self.recording: self.frames = []

    def tick(self):
        idx = self.dev.currentData()
        if idx is None: return
        try:
            blk, _ = sd.rec(int(RATE * 0.05), samplerate=RATE, channels=CH,
                           dtype='float32', device=idx, blocking=True)
        except Exception as e:
            self.status.setText(f"Error: {e}"); return
        rms = float(np.sqrt(np.mean(blk ** 2))) * 100
        self.bar.setValue(min(100, int(rms * 4)))
        self.lbl.setText(f"Level: {rms:5.1f}   {'🔴 CLIP' if rms > 90 else '🟢 OK' if rms > 2 else '… quiet'}")
        if self.recording:
            self.frames.append(blk.copy())

    def dump(self):
        if not self.frames: return
        data = (np.concatenate(self.frames) * 32767).astype(np.int16)
        fn = datetime.datetime.now().strftime("mic_%Y%m%d_%H%M%S.wav")
        with wave.open(fn, 'wb') as w:
            w.setnchannels(CH); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(data.tobytes())
        self.status.setText(f"Saved {fn} ({len(data)/RATE:.1f}s)")
        self.save.setEnabled(False)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = MicTester(); w.show(); sys.exit(app.exec_())
```

**Stdlib-only fallback** (no PyQt5/sounddevice — uses `tkinter` + `arecord` subprocess; works on a bare MakuluLinux install):

```python
#!/usr/bin/env python3
# mic_tester_tk.py — Tkinter mic meter using only stdlib + arecord
import audioop, queue, subprocess, threading, tkinter as tk, wave, datetime

RATE, CH, SW = 16000, 1, 2
q = queue.Queue()

def reader(dev):
    p = subprocess.Popen(["arecord", "-q", "-t", "raw", "-f", "S16_LE",
                          "-r", str(RATE), "-c", str(CH), "-D", dev],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    while True:
        b = p.stdout.read(RATE // 20 * SW)
        if not b: break
        q.put(audioop.rms(b, SW))

root = tk.Tk(); root.title("Microphone Tester"); root.geometry("420x180")
bar = tk.Canvas(root, height=28, bg="#222", highlightthickness=0); bar.pack(fill="x", padx=10, pady=10)
lbl = tk.Label(root, text="Level: --"); lbl.pack()
frames, rec = [], False

def tick():
    try: rms = q.get_nowait()
    except queue.Empty: rms = 0
    frames.append(rms) if rec else None
    bar.delete("all"); bar.create_rectangle(0, 0, min(400, rms * 4), 28, fill="#2ecc71")
    lbl.config(text=f"Level: {rms}   {'QUIET' if rms < 20 else 'OK' if rms < 9000 else 'LOUD'}")
    root.after(50, tick)

def toggle():
    global rec, frames
    rec = not rec; frames = [] if rec else frames
    btn.config(text="■ Stop" if rec else "● Record")

def dump():
    fn = datetime.datetime.now().strftime("mic_%Y%m%d_%H%M%S.wav")
    tk.messagebox.showinfo("Saved", f"{len(frames)*0.05:.1f}s captured → {fn}\n(use 'arecord' for full WAV)")

btn = tk.Button(root, text="● Record", command=toggle); btn.pack(pady=6)
threading.Thread(target=reader, args=("default",), daemon=True).start()
tick(); root.mainloop()
```

### Phase 3 — Environment + validation (always do this)

```bash
cd /home/nik/workspace/<project>
python3 -m venv .venv && . .venv/bin/activate
pip install -q numpy sounddevice PyQt5        # PyQt5 optional
cat > requirements.txt <<'EOF'
numpy
sounddevice
PyQt5
EOF

# Syntax + import validation BEFORE telling the user it works
python3 -m py_compile mic_tester.py mic_tester_tk.py test_mic_tester.py && echo "SYNTAX OK"
python3 -c "import ast,sys; [ast.parse(open(f).read(), f) for f in ['mic_tester.py']]; print('AST OK')"

# Headless smoke test (no display in session? use offscreen)
QT_QPA_PLATFORM=offscreen timeout 8 python3 mic_tester.py && echo "GUI STARTS OK"
```

Launch for the user: `python3 mic_tester.py` (KDE: it will appear in the taskbar; add a `.desktop` file to `~/.local/share/applications/` if a menu entry is wanted).

---

## Pitfalls & Troubleshooting

| Symptom | Cause / Fix |
|---|---|
| `arecord: main:722: audio open error: Device or resource busy` | Another app holds the device → `sudo fuser -v /dev/snd/*`, kill it, or use `plughw:` / `pulse` device instead of `hw:` |
| Mic works in `arecord` but app is silent | App is bound to the wrong device. Set `pactl set-default-source` and restart the app; check `pavucontrol` → *Recording* tab |
| Fix disappears after reboot | ALSA state not saved → `sudo alsactl store` (or `alsactl -f /var/lib/alsa/asound.state store`) |
| `ModuleNotFoundError: PyQt5` / `sounddevice` | Not installed or wrong venv → `pip install PyQt5 sounddevice`; on Debian/Makulu use `sudo apt install python3-pyqt5 python3-sounddevice` |
| `could not open default device` from `sounddevice` | PortAudio missing ALSA/Pulse backend → `python3 -c "import sounddevice; print(sounddevice.query_devices())"`; if empty, install `libportaudio2` |
| GUI won't start over SSH / cron | No `$DISPLAY` → run locally, or `QT_QPA_PLATFORM=offscreen` for a smoke test only |
| `wpctl`/`pactl` say "Connection refused" | User audio services dead → `systemctl --user restart wireplumber pipewire pipewire-pulse` |
| Level meter always 0 even though `arecord` works | Reading raw bytes with wrong width → `audioop.rms(data, 2)` for S16_LE; for float32 use `numpy.sqrt(np.mean(x**2))` |
| Clipping / distortion | Lower `amixer -c 0 sset Capture 60%` and/or `pactl set-source-volume <src> 70%` |
| User added to `audio` group but still denied | Group membership needs a **re-login** (or `newgrp audio`) |
| Only "Monitor of …" appears in the list | You listed `.monitor` sources — filter them out (`grep -v '\.monitor'`) |
| Laptop internal mic silent, headset mic works | Wrong `Input Source` mux → `amixer -c 0 sset 'Input Source' 'Internal Mic'` |

**Reporting rule:** always finish with a concrete verification (`parec` RMS value or a recorded WAV the user can play back), not just "should work now".
