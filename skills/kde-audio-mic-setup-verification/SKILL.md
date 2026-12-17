---
name: kde-audio-mic-setup-verification
description: Automates the setup and diagnostic testing of microphone inputs in KDE Plasma environments using PulseAudio/Pipewire CLI tools and Python validation scripts.
triggers: ["setup microphone", "test voice recording", "mic not working", "audio input troubleshooting", "validate recording hardware"]
---

# KDE Audio Microphone Setup & Verification

## Overview
This skill provides a structured method for configuring and testing audio input devices on a Linux system (specifically MakuluLinux/KDE Plasma). It combines system-level checks (ALSA/PulseAudio/Pipewire) with automated Python validation to ensure hardware is correctly detected, configured, and capable of recording.

## Proven Procedure

### 1. Identify and Configure Audio Input
Use `pactl` to identify the device and set it as the default source.

1.  **List available sources:**
    ```bash
    pactl list sources short
    ```
2.  **Set default source (replace `<index>` with the ID from the previous step):**
    ```bash
    pactl set-default-source <index>
    ```
3.  **Ensure unmuted state:**
    ```bash
    pactl set-source-mute @DEFAULT_SOURCE@ 0
    pactl set-source-volume @DEFAULT_SOURCE@ 100%
    ```

### 2. Automated Diagnostic Script
Use the following Python approach (requires `sounddevice` and `scipy`) to verify the audio pipeline:

```python
import sounddevice as sd
from scipy.io.wavfile import write
import sys

# 1. List devices
print("Available devices:")
print(sd.query_devices())

# 2. Basic test recording (5 seconds)
fs = 44100
seconds = 5
print("Recording for 5 seconds...")
try:
    recording = sd.rec(int(seconds * fs), samplerate=fs, channels=1)
    sd.wait()
    print("Recording finished.")
    write('output.wav', fs, recording)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
```

## Pitfalls & Troubleshooting
*   **Permissions:** Ensure your user is in the `audio` group (`sudo usermod -aG audio $USER`).
*   **Conflicting Servers:** If using Pipewire-Pulse, ensure `pipewire-pulse` is running. `pactl` commands usually abstract this away, but if `pactl` hangs, check `systemctl --user status pipewire`.
*   **Hardware Mute:** Many headsets have physical mute buttons that override software settings. Always verify physical hardware state first.
