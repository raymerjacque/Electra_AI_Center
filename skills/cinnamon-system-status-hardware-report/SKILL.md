---
name: cinnamon-system-status-hardware-report
description: Produces a complete, verified system status and hardware inventory report (OS/kernel, CPU, RAM/zram, disk, GPU, audio, failed services, top consumers) on MakuluLinux AI-OS. Use when the user asks to "check system status", "what hardware do I have", "run a health check", or "is my system healthy".
triggers: ["check system status", "what hardware do I have", "system health check", "hardware inventory", "show my specs", "is my system healthy", "check disk and memory usage"]
---

# System Status & Hardware Report

## Overview
A single consolidated procedure for answering "check system status and hardware" without trial-and-error. It gathers OS/kernel identity, CPU topology, memory + zram swap, block devices and filesystem usage, GPU (integrated + discrete), audio sink state, failed systemd units, and top resource consumers — then interprets the numbers (load vs. core count, zram being unused, hybrid GPU) instead of dumping raw output.

This is a **generic OS/backend** task (no desktop prefix). Only the session line (`$XDG_CURRENT_DESKTOP` / X11 vs Wayland) is desktop-aware.

## Proven Procedure

Run as one batched block so the report is assembled in a single pass:

```bash
# ---------- 1. OS / KERNEL / UPTIME ----------
echo "=== OS ==="; hostnamectl 2>/dev/null | sed -n '1,8p'
echo "=== KERNEL ==="; uname -sr
echo "=== SESSION ==="; echo "DE=${XDG_CURRENT_DESKTOP:-unknown} TYPE=${XDG_SESSION_TYPE:-unknown}"
echo "=== UPTIME/LOAD ==="; uptime; echo "cores=$(nproc)"

# ---------- 2. CPU ----------
lscpu | grep -E 'Model name|^CPU\(s\)|Thread\(s\)|Core\(s\)|Socket|MHz|Model name'

# ---------- 3. MEMORY + SWAP (zram aware) ----------
free -h
swapon --show --output=NAME,TYPE,SIZE,USED,PRIO
zramctl 2>/dev/null || true

# ---------- 4. STORAGE ----------
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,MODEL 2>/dev/null
df -h -x tmpfs -x devtmpfs -x squashfs -x overlay | grep -Ev '^shm'

# ---------- 5. GPU (integrated + discrete) ----------
lspci -nnk | grep -EA3 'VGA|3D|Display'

# ---------- 6. AUDIO ----------
wpctl status 2>/dev/null | sed -n '1,25p' || \
pactl list sinks 2>/dev/null | grep -E 'Sink #|Mute:|Volume: front-(left|right)'

# ---------- 7. SERVICE HEALTH ----------
systemctl --failed --no-pager --plain 2>/dev/null

# ---------- 8. TOP CONSUMERS ----------
ps -eo pcpu,pmem,comm --sort=-pcpu | head -12
```

### Optional deep-dive (only if the user asks for more)
```bash
inxi -Fxz                      # if pciutils/inxi present — one-shot full inventory
sensors 2>/dev/null             # temperatures (needs lm-sensors)
sudo smartctl -H /dev/sda       # disk SMART health
sudo dmidecode -t memory        # DIMM population / max RAM
journalctl -p 3 -b --no-pager | tail -30   # errors this boot
```

### Report format to return to the user
Group into: **System** (distro, DE/session, kernel, uptime, load) · **Hardware** (CPU cores/threads, RAM used/available, swap type, disk model/size/used%, GPU integrated + discrete) · **Health** (failed services, top consumers, notable volumes). Always state load average **relative to `nproc`** (e.g. "load ~1.0 on 8 threads = healthy").

## Pitfalls & Troubleshooting

- **`inxi` / `lspci` / `sensors` missing** → install `inxi pciutils lm-sensors` via `apt`; otherwise fall back to `/proc/cpuinfo`, `/proc/meminfo`, `/sys/block/*/device/model`, and `ls /sys/class/drm/`.
- **`free -h` "free" looks tiny** → report the **available** column, not `free`. Linux uses spare RAM for cache; low `free` is normal.
- **zram swap shows 0 used** → this is *good*, not a fault. zram is compressed RAM swap; unused swap means real RAM is sufficient. Do not report it as "swap not configured".
- **Two GPUs listed (e.g. Intel HD 4600 + AMD Oland)** → hybrid/PRIME setup. The discrete card is usually idle unless offload is enabled. Check with `prime-select query` (NVIDIA/Intel) or `DRI_PRIME` env; do not claim both are active.
- **`systemctl --failed` empty output** → means healthy; say "no failed units" rather than assuming the command failed.
- **`dmidecode` / `smartctl` need root** → prefix with `sudo`; if passwordless sudo is unavailable, skip and note it instead of hanging on a prompt.
- **`df` noise** → always exclude `tmpfs`, `devtmpfs`, `squashfs`, `overlay`, and `shm` or the output is unreadable.
- **Load average misread** → compare against `nproc` (threads), not core count. Load 8 on 4 cores/8 threads is fine; load 8 on 2 threads is not.
- **Avoid long-running scans** (full `fsck`, `badblocks`, recursive `du /`) during a status check — they block the terminal and can hammer a spinning disk (`/dev/sda` here is HDD-class). Use `timeout 10 ...` for anything speculative.
