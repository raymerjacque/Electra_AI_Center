---
name: kde-audio-mic-diagnostics
description: Provides a comprehensive diagnostic procedure for troubleshooting and verifying microphone input using system-level tools (pactl, arecord) and programmatic verification (python sounddevice).
triggers: ["troubleshoot microphone", "test microphone input", "check audio input device", "verify microphone recording", "audio input not working"]
---

# KDE Audio Microphone Diagnostics

## Overview
This skill consolidates the workflow for debugging and verifying microphone functionality in a KDE Plasma environment. It uses a multi-layered approach: system-level source detection, ALSA/OSS hardware testing, and high-level Python verification. Use this when a user reports microphone issues or needs to validate input integrity.

## Proven Procedure
1.  **Detect Audio Sources:** Verify the system detects the microphone via PulseAudio/PipeWire.
    ```bash
    pactl list sources short
    ```

2.  **Verify Hardware Access:** Check if ALSA sees the capture device.
    ```bash
    arecord -l
    ```

3.  **Low-Level Test:** Perform a raw 5-second test recording via CLI to rule out application-specific issues.
    ```bash
    arecord -d 5 -f cd test_recording.wav
    # Listen to the result using a player like 'mpv' or 'ffplay'
    mpv test_recording.wav
    ```

4.  **Python Verification:** If the CLI test works but applications fail, use `sounddevice` to confirm Python environment access.
    ```python
    import sounddevice as sd
    import scipy.io.wavfile as wavf

    # Record 5 seconds at 44.1kHz stereo
    recording = sd.rec(5 * 44100, samplerate=44100, channels=2, dtype='int16')
    sd.wait()
    wavf.write('output.wav', 44100, recording)
    ```

## Pitfalls & Troubleshooting
*   **Permissions:** Ensure the user is in the `audio` group if hardware devices are not visible (`groups`).
*   **Muted Input:** Even if detected, input devices are often muted by default in `pavucontrol`. Always check "Input Devices" tab in `pavucontrol` (or System Settings -> Audio) to ensure the device is not muted or set to 0% volume.
*   **Exclusive Access:** If `arecord` fails with "Device or resource busy," another application (browser, Zoom, etc.) is likely holding the audio stream. Close other media-heavy applications before testing.
