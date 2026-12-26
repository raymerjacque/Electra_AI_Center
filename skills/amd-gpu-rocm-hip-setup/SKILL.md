---
name: amd-gpu-rocm-hip-setup
description: Use when installing, verifying, or troubleshooting AMD Radeon GPU graphics/compute stacks (Vulkan/RADV, OpenCL, ROCm, HIP) on MakuluLinux, including Navi 2/3 cards such as the RX 7800 XT, and when removing redundant Makulu Vulkan driver packages to reclaim disk space.
triggers: ["amd radeon driver install", "rx 7800 xt rocm", "install vulkan opencl amd gpu", "rocm hip setup linux", "remove mesa-amdgpu-vulkan-drivers", "amdgpu not detected / vulkaninfo fails"]
---

# AMD GPU + ROCm/HIP Setup (MakuluLinux)

## Overview
Covers the full AMD Radeon stack on MakuluLinux (Debian/Ubuntu base): kernel `amdgpu` driver, Mesa RADV Vulkan, OpenCL ICD, and the ROCm/HIP compute stack, plus cleanup of the redundant Makulu-shipped `mesa-amdgpu-vulkan-drivers` package.

Invoke this when a user asks to install/verify AMD GPU drivers, enable Vulkan or OpenCL on an Radeon card, get ROCm/HIP working (AI/ML workloads), or free space by dropping duplicate Vulkan driver packages.

Reference hardware used in the verified session: **AMD Radeon RX 7800 XT** (Navi 32, `gfx1030`, RDNA3) with Vulkan + OpenCL + ROCm 10.2 + HIP, and `mesa-amdgpu-vulkan-drivers` removed (~21.8 MB reclaimed).

## Proven Procedure

### 1. Identify the GPU and current driver state
```bash
lspci -nnk | grep -EA3 'VGA|3D|Display'
uname -r
ls -l /dev/dri/            # expect card0, card1, renderD128
```
Note the PCI ID (RX 7800 XT = `1002:744C`) and the kernel driver in use — it must be `amdgpu`.

### 2. Kernel driver + firmware (usually already present)
```bash
sudo apt update
sudo apt install --reinstall linux-firmware firmware-amd-graphics
sudo apt install --reinstall xserver-xorg-video-amdgpu mesa-va-drivers mesa-vdpau-drivers
```
`amdgpu` is built into the kernel; no proprietary installer is needed for display acceleration.

### 3. Vulkan (RADV) — keep this working before removing anything
```bash
sudo apt install mesa-vulkan-drivers libvulkan1 vulkan-tools
vulkaninfo --summary | grep -iE 'deviceName|driverName'
```
Expected: `driverName = radv`, `deviceName = AMD Radeon RX 7800 XT (RADV NAVI32)`.

### 4. OpenCL
```bash
sudo apt install mesa-opencl-icd clinfo ocl-icd-libopencl1
clinfo | grep -iE 'Device Name|Device Type|Platform Name'
```
`mesa-opencl-icd` gives RADV-based OpenCL 2.x/3.0. ROCm's `rocm-opencl-runtime` can be added later for compute-oriented OpenCL.

### 5. ROCm + HIP
```bash
# ROCm user-space from the AMD/ROCm repo or Makulu ROCm meta-package
sudo apt install rocm hip-runtime-amd rocm-smi rocminfo rocm-hip-runtime
# or, if using AMD's installer:
# wget https://repo.radeon.com/amdgpu-install/latest/ubuntu/<codename>/amdgpu-install_*.deb
# sudo apt install ./amdgpu-install_*.deb && sudo amdgpu-install --usecase=rocm,hip --no-dkms
```

### 6. Device permissions (the #1 cause of "ROCm sees no GPU")
```bash
sudo usermod -aG render,video $USER
sudo tee /etc/udev/rules.d/70-amdgpu.rules >/dev/null <<'EOF'
KERNEL=="kfd",              MODE="0666", GROUP="render"
KERNEL=="renderD*",         MODE="0666", GROUP="render"
EOF
sudo udevadm control --reload-rules && sudo udevadm trigger
# log out / log back in (or reboot) for group membership to apply
groups | grep -E 'render|video'
```

### 7. Verify the compute stack
```bash
rocminfo | grep -i 'Name:'          # should list gfx1030
rocm-smi                            # temps, VRAM, clocks
hipconfig --full | head -20
hipinfo 2>/dev/null || ls /opt/rocm*/bin/hip*
```

### 8. RDNA3 gfx override (needed by many ML frameworks)
```bash
echo 'export HSA_OVERRIDE_GFX_VERSION=10.3.0' | sudo tee /etc/profile.d/rocm-gfx.sh
echo 'export HSA_ENABLE_SDMA=0'               | sudo tee -a /etc/profile.d/rocm-gfx.sh
source /etc/profile.d/rocm-gfx.sh
```
`gfx1030` → `10.3.0`. (Navi 21/RX 6800-6900 = `gfx1030` too; Navi 31/RX 7900 = `gfx1100` → `11.0.0`.)

### 9. Remove the redundant Makulu Vulkan package (space reclaim)
Only do this **after** step 3 confirms `mesa-vulkan-drivers`/RADV is active:
```bash
apt-cache show mesa-amdgpu-vulkan-drivers | head -20   # inspect what it pulls
sudo apt remove mesa-amdgpu-vulkan-drivers
sudo apt autoremove --purge
vulkaninfo --summary | grep -i driverName              # MUST still say radv
df -h /
```
Verified result: ~21.8 MB freed, Vulkan still functional via Mesa RADV.

## Pitfalls & Troubleshooting

- **Vulkan dies after removing `mesa-amdgpu-vulkan-drivers`** → the Makulu package was the only ICD providing the driver. Reinstall `mesa-vulkan-drivers`, then check `/usr/share/vulkan/icd.d/radeon_icd.*.json` exists. Always run `vulkaninfo --summary` before and after removal.
- **`rocminfo` shows "No GPU agents available"** → user is not in `render`/`video`, or `/dev/kfd` is missing. Check `ls -l /dev/kfd`; if absent, `amdkfd` isn't loaded (`sudo modprobe amdkfd`) or Secure Boot is blocking the unsigned module (`mokutil --sb-state`; disable Secure Boot or sign the module).
- **ROCm works in shell but not in a service/container** → group membership isn't inherited by systemd units; add `SupplementaryGroups=render video` to the unit, or run with `--device /dev/kfd --device /dev/dri`.
- **PyTorch/TensorFlow reports unsupported gfx** → export `HSA_OVERRIDE_GFX_VERSION=10.3.0` before launching; some builds also need `HSA_ENABLE_SDMA=0` to avoid hangs.
- **Black screen / no display after driver change** → boot with kernel param `amdgpu.dc=0` or `nomodeset` to recover, then reinstall `linux-firmware`.
- **Don't install both AMD's `amdgpu-dkms` and the in-kernel `amdgpu`** — pick one; DKMS builds frequently fail on newer kernels.
- **`apt autoremove` after removing the Vulkan package** can drop shared Mesa libs — review the removal list first with `-s` (simulate).
- **Multiple GPUs (iGPU + dGPU)** → pin the compute device with `HIP_VISIBLE_DEVICES=0` / `ROCR_VISIBLE_DEVICES=0` and set `DRI_PRIME=1` for graphics.
