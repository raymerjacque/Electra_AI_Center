---
name: ai-os-hardware-audio-troubleshooting
description: A standardized diagnostic procedure to verify USB audio device detection at the kernel and bus level when a microphone or interface is not showing up in sound settings.
triggers: ["microphone not detected", "usb audio device not found", "audio hardware diagnostics", "troubleshoot usb microphone", "is my audio device plugged in"]
---

# AI-OS Hardware Audio Troubleshooting

## Overview
Use this skill when a user reports that an external audio device (USB microphone, audio interface) is not working. Instead of immediately tweaking software configs (PulseAudio/PipeWire), this skill forces a hardware-level verification to determine if the issue is physical, driver-related, or software-related.

## Proven Procedure
When a user reports a non-functional USB audio device, execute the following diagnostic sequence to verify kernel/bus detection:

1. **Check USB Bus Enumeration:**
   Run `lsusb` to see if the device is physically detected by the USB controller.
   ```bash
   lsusb
   ```
   *If the device is missing here, the issue is physical (cable, port, or device failure).*

2. **Check Kernel Tree:**
   Verify the USB device tree to see if it is recognized as an audio device.
   ```bash
   lsusb -t
   ```
   Look for `Driver=snd-usb-audio`. If the device appears but lacks this driver, the issue is driver/kernel support.

3. **Verify Kernel Module:**
   Check if the necessary audio kernel module is active.
   ```bash
   lsmod | grep snd_usb_audio
   ```

4. **Examine System Logs for Hardware Rejection:**
   Check the kernel ring buffer for USB connection events.
   ```bash
   dmesg | grep -i usb | tail -n 20
   ```
   *Look for "new high-speed USB device" or "device not accepting address" (which often indicates a power or cable issue).*

5. **Final Determination:**
   *   **Device not in `lsusb`:** Hardware failure, faulty cable, or incompatible USB port (try another port).
   *   **Device in `lsusb` but no audio input:** Software/Volume configuration issue (refer to `ai-os-audio-and-sound`).

## Pitfalls & Troubleshooting
- **USB Power:** If the device appears in `lsusb` but disconnects repeatedly, it is likely a power delivery issue (common with cheap USB hubs). Always advise testing with a direct port on the motherboard.
- **Permission Denied:** If commands like `dmesg` fail, suggest using `sudo`.
- **False Positives:** Do not assume a device is working just because it shows up in `lsusb`; ensure it is successfully attached to the `snd-usb-audio` driver in the `lsusb -t` output.
