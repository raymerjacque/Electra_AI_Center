---
name: gpu-vram-diagnostics
description: Provides a procedure to query GPU hardware details via lspci and report total VRAM usage using the Linux kernel DRM sysfs interface.
triggers: ["check gpu vram", "get video memory usage", "diagnose gpu hardware", "read drm vram info"]
---

# GPU VRAM Diagnostics

## Overview
This skill provides a reliable method to identify the installed GPU and extract its current VRAM allocation directly from the Linux kernel's DRM (Direct Rendering Manager) sysfs interface. This is useful for troubleshooting graphics performance, validating driver recognition, or monitoring available video memory.

## Proven Procedure

### 1. Identify GPU via lspci
Use the `lspci` command to find the controller name. Filter by `VGA` or `3D` to isolate the GPU.
```bash
lspci | grep -E 'VGA|3D'
```

### 2. Query VRAM via DRM sysfs
The Linux kernel exposes VRAM information for DRM-enabled drivers (e.g., AMDGPU, i915) at `/sys/class/drm/card*/device/mem_info_vram_total`. The value returned is in bytes.

To list all available GPU cards and their VRAM:
```bash
for card in /sys/class/drm/card*; do
    if [ -f "$card/device/mem_info_vram_total" ]; then
        bytes=$(cat "$card/device/mem_info_vram_total")
        # Convert bytes to MiB
        mibs=$((bytes / 1024 / 1024))
        echo "$(basename "$card"): $mibs MiB"
    fi
done
```

## Pitfalls & Troubleshooting
*   **Missing `mem_info_vram_total`:** This file only exists if the kernel driver supports the DRM memory accounting interface (e.g., `amdgpu` or `i915` drivers). If the file is missing, the driver may not support this sysfs reporting method, or the GPU is running on a generic framebuffer driver.
*   **Multi-GPU Systems:** Always verify `card0` vs `card1`. In hybrid laptop setups (iGPU + dGPU), `card0` is often the integrated graphics, and `card1` is the discrete card.
*   **Units:** The sysfs file reports raw bytes. Always divide by `1024 * 1024` to get MiB, or `1024^3` to get GiB.
