---
name: kde-linux-virtualization-setup
description: Procedures for installing and configuring virtualization software (VirtualBox, KVM/QEMU) on Linux including locale and dependency management.
triggers: ["install virtualization software", "set up virtual machine manager", "virtualbox installation", "configure qemu for gui"]
---

# Linux Virtualization Setup

## Overview
This skill provides standardized procedures for setting up virtualization tools on Linux, including ensuring correct UI localization and base dependencies for GUI-based management.

## Proven Procedure
To install and configure VirtualBox (the standard GUI-based hypervisor), follow these steps:

1. **Install VirtualBox and Extension Pack**:
   ```bash
   sudo apt update
   sudo apt install virtualbox virtualbox-ext-pack
   ```

2. **Verify System Locale**:
   Ensure the locale is set to support the GUI language:
   ```bash
   localectl status
   # If not ru_RU.UTF-8, generate and set:
   sudo locale-gen ru_RU.UTF-8
   sudo localectl set-locale LANG=ru_RU.UTF-8
   ```

3. **Configure VirtualBox Language**:
   If the GUI does not automatically pick up the system locale:
   - Open VirtualBox.
   - Navigate to **File** -> **Preferences** (Ctrl+G).
   - Go to the **Language** tab.
   - Select the desired language from the list.
   - Restart the application.

## Pitfalls & Troubleshooting
- **Kernel Modules**: If the VirtualBox service fails to start, ensure the kernel headers are installed: `sudo apt install linux-headers-$(uname -r)`.
- **Group Permissions**: Ensure the current user is in the `vboxusers` group to access USB devices: `sudo usermod -aG vboxusers $USER`.
- **Wayland Compatibility**: VirtualBox may occasionally have issues with Wayland sessions; if the window is unresponsive, try switching to an X11 session or checking for `virtualbox-qt` package updates.
