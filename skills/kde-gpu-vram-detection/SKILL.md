---
name: kde-gpu-vram-detection
description: Detect the host GPU model and dedicated VRAM from `lspci` plus DRM sysfs (`/sys/class/drm/card*/device/mem_info_vram_total`) and report/emit it in MiB and GiB. Use when asked to inspect GPU hardware, report VRAM size, verify GPU passthrough/availability, or write GPU info to a file.
triggers: ["check GPU VRAM", "how much VRAM does this GPU have", "lspci GPU detection", "write GPU name and VRAM to a file", "read mem_info_vram_total sysfs"]
---

# GPU VRAM Detection (lspci + DRM sysfs)

## Overview
Determines the physical GPU model and its **dedicated VRAM** on Linux without installing any tools, using only `lspci` and the kernel's DRM sysfs interface. Required whenever a task asks to "inspect the GPU", "report VRAM in MiB/GiB", or "write GPU info to `gpu_vram.txt`".

This is a **generic OS/hardware** task — no desktop-environment prefix applies (works identically on Cinnamon, KDE, XFCE, headless, or over SSH).

## Proven Procedure

### 1. One-shot inspection (the canonical command)
```bash
lspci -nn | grep -iE 'vga|3d|display' && grep -H . /sys/class/drm/card*/device/mem_info_vram_* 2>/dev/null
```
- `lspci -nn` gives the model **and** the PCI ID (e.g. `[1002:7340]`).
- `mem_info_vram_total` / `mem_info_vram_used` / `mem_info_gtt_total` are **raw byte counts** (amdgpu exposes these).

### 2. Map each DRM card to its PCI device (critical on multi-GPU hosts)
```bash
for c in /sys/class/drm/card[0-9]; do
  [ -e "$c/device" ] || continue
  pci=$(basename "$(readlink -f "$c/device")")     # e.g. 0000:07:00.0
  name=$(lspci -nn -s "${pci#0000:}" | cut -d' ' -f2-)
  total=$(cat "$c/device/mem_info_vram_total" 2>/dev/null || echo NA)
  echo "$c -> $pci | $name | vram_total=${total}"
done
```
`card0` is frequently the **integrated** GPU and `card1` the discrete one — never assume card0 is the interesting one.

### 3. Convert bytes → MiB / GiB and write the report
```bash
mkdir -p "$(dirname ./gpu_vram.txt)"   # avoid "No such file or directory" on relative paths

{
  for c in /sys/class/drm/card[0-9]; do
    [ -e "$c/device/mem_info_vram_total" ] || continue
    pci=$(basename "$(readlink -f "$c/device")")
    name=$(lspci -nn -s "${pci#0000:}" | cut -d' ' -f2-)
    b=$(cat "$c/device/mem_info_vram_total")
    u=$(cat "$c/device/mem_info_vram_used" 2>/dev/null || echo 0)
    printf '%s | %s | VRAM: %d MiB (%.2f GiB) | used: %d MiB\n' \
      "$c" "$name" "$((b/1048576))" "$(awk -v x="$b" 'BEGIN{printf "%.2f", x/1073741824}')" "$((u/1048576))"
  done
} > ./gpu_vram.txt

cat ./gpu_vram.txt
```
Divisors: **MiB = 1048576**, **GiB = 1073741824**.

### 4. Fallbacks when `mem_info_vram_total` is absent
```bash
# NVIDIA
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
# Intel / any card, via debugfs (needs root)
sudo cat /sys/kernel/debug/dri/0/i915_gem_mm 2>/dev/null
# Generic driver + PCI ID mapping
cat /sys/class/drm/card*/device/vendor /sys/class/drm/card*/device/device
```
Vendor IDs: `0x1002` = AMD, `0x10DE` = NVIDIA, `0x8086` = Intel, `0x1AF4` = virtio-gpu.

## Pitfalls & Troubleshooting
- **`[Errno 2] No such file or directory: './gpu_vram.txt'`** — the working directory (often a temp bench dir like `/tmp/electra_bench_cmd_XX/`) does not exist or the shell CWD differs from the tool CWD. Always `mkdir -p` the parent, or write with an absolute path, then verify with a **single** `cat` (do not re-read the file repeatedly).
- **lspci model ≠ sysfs VRAM owner.** On hybrid hosts `lspci` may list several display controllers (e.g. an older `Navi 14 / RX 5500` entry plus the active `Vega / Cezanne` iGPU). Only the card whose `device` symlink resolves to the PCI address you matched owns the VRAM figure — use step 2 instead of eyeballing the first `lspci` line.
- **Integrated GPUs report a small placeholder** (e.g. 512 MiB) even though they share system RAM; the real shared pool is `mem_info_gtt_total`, not `mem_info_vram_total`. State this explicitly in the answer.
- **`grep` on a missing sysfs file** spams errors — always append `2>/dev/null` and guard with `[ -e ... ]`.
- **Values are bytes, not MiB.** Reporting `256` for a 256 MiB card means you forgot the division; conversely `17179869184` bytes = 16384 MiB = 16 GiB.
- **Headless / no DRM node:** if `/sys/class/drm/` is empty, the GPU is unbound (no driver loaded) or you are in a container/VM — fall back to `lspci -k` to show the bound kernel driver.
- **Permission:** all `mem_info_*` files are world-readable; only `/sys/kernel/debug/...` paths need root.
