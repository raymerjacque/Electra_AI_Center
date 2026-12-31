---
name: gpu-hardware-inventory
description: Automates the detection of GPU model and total VRAM size using lspci and sysfs DRM nodes, exporting results to a local file.
triggers: ["get gpu information", "check vram size", "log gpu and memory to file", "identify graphics card hardware"]
---

# GPU Hardware Inventory

## Overview
This skill provides a standardized way to query the system's graphics card model and its available Video RAM (VRAM) via kernel sysfs nodes. It is useful for debugging hardware performance issues, verifying driver/hardware detection, or documenting system specifications.

## Proven Procedure
1. **Identify the GPU Name**: Use `lspci` to pull the hardware vendor and device string.
   ```bash
   lspci -v | grep -A 10 VGA | grep "VGA compatible controller" | cut -d ':' -f3-
   ```
2. **Retrieve VRAM in Bytes**: Access the DRM sysfs interface for every card found.
   ```bash
   cat /sys/class/drm/card*/device/mem_info_vram_total
   ```
3. **Format and Export**: Pipe the results into a readable format. For example, to output to `gpu_vram.txt`:
   ```bash
   GPU_NAME=$(lspci -v | grep -A 10 VGA | grep "VGA compatible controller" | cut -d ':' -f3- | head -n 1)
   VRAM_BYTES=$(cat /sys/class/drm/card0/device/mem_info_vram_total)
   VRAM_GIB=$((VRAM_BYTES / 1024 / 1024 / 1024))
   echo "$GPU_NAME, $VRAM_GIB GiB" > ./gpu_vram.txt
   ```

## Pitfalls & Troubleshooting
- **Multiple GPUs**: If the system has integrated and discrete graphics, `/sys/class/drm/card*` may return multiple values. Always verify which `cardX` index corresponds to the primary output using `ls -l /sys/class/drm/card*`.
- **Permissions**: This procedure typically runs as a standard user; however, if sysfs permissions are restricted, `sudo` may be required to read `mem_info_vram_total`.
- **Kernel Support**: This method relies on the DRM/KMS subsystem. It is standard for modern Linux kernels but may not work on very old hardware or non-DRM drivers (e.g., proprietary drivers that do not expose standard sysfs DRM paths).
