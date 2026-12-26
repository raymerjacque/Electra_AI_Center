---
name: amdgpu-install-debian-ai-os
description: Install AMD GPU drivers (Vulkan, OpenCL, ROCm, HIP) on MakuluLinux AI-OS / Debian 13 (trixie) using amdgpu-install, including OS spoofing, repository codename patching, dependency workarounds, and DKMS removal when kernel builds fail.
triggers: ["install amdgpu drivers", "amdgpu-install Debian 13", "AMD Radeon RX 7800 XT Linux drivers", "ROCm HIP OpenCL AMD GPU MakuluLinux", "amdgpu-install os-release spoofing", "mesa-amdgpu-vulkan-drivers libdisplay-info1 force-depends"]
---

# AMD GPU Driver Installation on MakuluLinux AI-OS (Debian 13/trixie)

## Overview
This skill covers the non-trivial installation of the AMD AMDGPU driver stack (amdgpu-install 31.70.317000) on MakuluLinux AI-OS, a Debian 13 (trixie) derivative that the official AMD installer does not natively recognize. It includes spoofing `/etc/os-release`, patching repository codenames, forcing packages with missing dependencies, removing the DKMS module when kernel builds fail, and installing the core user-space components for Vulkan (RADV), OpenCL (ROCR), ROCm, and HIP.

## Proven Procedure

1. **Install the AMD installer package**
   ```bash
   cd Downloads
   sudo dpkg -i amdgpu-install_31.70.317000-1_all.deb
   ```

2. **Spoof the OS identity** (the installer rejects `ID=ai-os`)
   ```bash
   sudo cp /etc/os-release /etc/os-release.bak
   sudo sed -i 's/^ID=ai-os/ID=debian/' /etc/os-release
   # If VERSION_CODENAME exists and is not debian, adjust accordingly
   ```

3. **Patch repository codename** (AMD repo uses `resolute`; Debian 13 needs `noble`)
   ```bash
   sudo sed -i 's/resolute/noble/g' /etc/apt/sources.list.d/amdgpu.list
   # or wherever the amdgpu repo list lives
   ```

4. **Update package index**
   ```bash
   sudo apt update
   ```

5. **Run the AMD installer with desired use cases**
   ```bash
   sudo amdgpu-install --usecase=graphics,opencl,rocm,hip \
       --vulkan=radv --opencl=rocr --gfxversion=all
   ```

6. **Force-install Vulkan drivers if dependency is missing**
   If `mesa-amdgpu-vulkan-drivers` fails because `libdisplay-info1` is absent in Debian 13:
   ```bash
   sudo dpkg -i --force-depends /var/cache/apt/archives/mesa-amdgpu-vulkan-drivers_*.deb
   # or download the .deb manually and install with --force-depends
   ```

7. **Remove amdgpu-dkms if kernel module build fails**
   On kernel 7.2.12 the DKMS build may fail. Remove it to avoid broken package state:
   ```bash
   sudo apt remove --purge amdgpu-dkms
   ```

8. **Install core AMDGPU user-space components**
   ```bash
   sudo apt install amdgpu-core amdgpu-lib amdgpu-lib32 amdrocm amdrocm-opencl amdrocm-runtime
   ```

9. **Restore original OS identification**
   ```bash
   sudo cp /etc/os-release.bak /etc/os-release
   # or manually set ID=ai-os
   ```

### Verification
- Vulkan: `vulkaninfo | grep -i navi` → should show `RADV NAVI32`
- OpenCL: `clinfo` → should list `AMD Accelerated Parallel Processing, OpenCL 2.1`
- ROCm/HIP: `rocminfo` or check `amdrocm 10.2.0-2` / `amdrocm-runtime10.2` installation

## Pitfalls & Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Installer says OS not supported | `/etc/os-release` has `ID=ai-os` | Temporarily change to `ID=debian`, restore after install |
| Repository signature/codename errors | Repo points to `resolute` (Makulu codename) | Replace `resolute` with `noble` in AMD repo sources |
| `mesa-amdgpu-vulkan-drivers` unmet dependency `libdisplay-info1` | Package missing in Debian 13 repos | Install with `dpkg -i --force-depends` |
| `amdgpu-dkms` build fails on kernel 7.2.12 | DKMS module incompatible with current kernel | `apt remove --purge amdgpu-dkms`; user-space components still work |
| Broken packages after forced install | `--force-depends` skips dependency checks | Run `sudo apt --fix-broken install` carefully; may need manual `.deb` resolution |

**Note:** This procedure is specific to Debian 13 / trixie-based MakuluLinux AI-OS. On standard Ubuntu/Debian releases, the official `amdgpu-install` workflow should work without OS spoofing or codename patching.
