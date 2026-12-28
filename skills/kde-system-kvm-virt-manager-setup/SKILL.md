---
name: kde-system-kvm-virt-manager-setup
description: Automated installation and configuration of KVM, libvirt, and virt-manager for Linux virtualization.
triggers: ["install kvm", "setup virt-manager", "virtualization setup", "linux hypervisor installation"]
---

# KVM and Virt-Manager Setup

## Overview
This skill handles the installation and configuration of a native Linux virtualization stack (KVM/QEMU) managed by `virt-manager`. It replaces proprietary or heavier hypervisors like VirtualBox or VMware, ensuring better performance and tighter system integration.

## Proven Procedure
To deploy the KVM stack and ensure proper user permissions for managing VMs without root:

1. **Install required packages:**
   ```bash
   sudo apt update
   sudo apt install qemu-kvm libvirt-daemon-system libvirt-clients bridge-utils virt-manager
   ```

2. **Enable and start the virtualization service:**
   ```bash
   sudo systemctl enable --now libvirtd
   ```

3. **Add the current user to the virtualization groups:**
   ```bash
   sudo usermod -aG libvirt $USER
   sudo usermod -aG kvm $USER
   ```

4. **Apply permissions:**
   Log out and log back in for group changes to take effect. Verify service status:
   ```bash
   systemctl status libvirtd
   ```

## Pitfalls & Troubleshooting
* **Permission Denied:** If `virt-manager` complains about connection errors, ensure the user has been added to the `libvirt` group and a re-login has been performed.
* **Nested Virtualization:** If running inside a VM, ensure the host CPU pass-through is enabled in the parent hypervisor settings.
* **Localization:** If the interface is not in the desired language, ensure the system locale (e.g., `ru_RU.UTF-8`) is correctly generated in `/etc/locale.gen` and updated via `sudo locale-gen`.
