---
name: bootloader-grub-efi-repair
description: Procedures for resolving EFI partition detection errors and mount conflicts during GRUB installation or repair.
triggers: ["fix grub efi error", "grub-install efi partition invalid", "resolve /boot/efi target is busy", "bootloader installation failed"]
---

# Bootloader GRUB EFI Repair

## Overview
This skill addresses common errors encountered when reinstalling or repairing the GRUB bootloader on EFI systems, specifically handling "partition does not look like an EFI partition" errors and "target is busy" unmounting issues.

## Proven Procedure

### 1. Handling "Target is Busy"
If `/boot/efi` refuses to unmount due to a busy process, identify and kill the process holding it, then retry.

```bash
# Find the PID holding the mount
lsof +f -- /boot/efi

# If specific processes are found, kill them
# kill -9 <PID>

# Attempt to lazy unmount if normal unmount fails
umount -l /boot/efi
```

### 2. Validating/Re-mounting the EFI Partition
Ensure the correct partition is mounted to `/boot/efi`. Use `lsblk` to identify the correct ESP (EFI System Partition, usually FAT32, ~100-500MB).

```bash
# List block devices to identify the ESP
lsblk

# Mount the correct device (replace /dev/sdXn with actual device)
# mount /dev/sdXn /boot/efi
```

### 3. Executing GRUB Install
Once the partition is correctly mounted, ensure the correct architecture and target directory are specified.

```bash
# Re-install GRUB for EFI
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=GRUB --recheck

# Update grub configuration
update-grub
```

## Pitfalls & Troubleshooting
*   **Wrong Partition:** The most common cause for "doesn't look like an EFI partition" is pointing `grub-install` to a data partition or the root partition instead of the actual EFI System Partition (ESP). Double-check `lsblk` to confirm the partition has the correct type (usually `vfat`).
*   **Nested Mounts:** Occasionally, a previous failed install might have mounted a loop device or sub-mount inside `/boot/efi`. Use `findmnt` to inspect the tree.
*   **Non-EFI System:** Verify if the system was actually booted in UEFI mode. Run `[ -d /sys/firmware/efi ] && echo "EFI boot detected" || echo "Legacy BIOS boot detected"`. If Legacy mode is detected, EFI commands will fail.
