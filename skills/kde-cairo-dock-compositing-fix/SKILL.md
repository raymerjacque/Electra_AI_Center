---
name: kde-cairo-dock-compositing-fix
description: Troubleshoots screen compositing failures and cairo-dock integration issues in KDE Plasma, resolving core dumps, I2C permission errors, and broken package dependencies.
triggers: ["cairo-dock crash", "screen compositing failure", "powerdevil i2c error", "KDE Plasma display issues"]
---

# KDE Plasma Cairo-Dock Compositing Fix

## Overview
This skill resolves screen compositing failures and cairo-dock integration problems in KDE Plasma desktop environments. It addresses core dumps from cairo-dock, powerdevil I2C permission errors, and related display configuration issues that arise after attempting to modify desktop effects or dock configurations.

## Proven Procedure
Step-by-step verified instructions learned from the session:

1. **Identify the source of core dumps**: Check recent system logs for cairo-dock processes dumping core (indicates segmentation faults or library conflicts)
   ```
   journalctl -u cairo-dock | grep core
   systemd-coredump list
   ```

2. **Fix powerdevil I2C permission errors**: 
   - The error `EACCES(-13): Permission denied opening /dev/i2c-5` through `/dev/i2c-15` indicates powerdevil lacks I2C access
   - Solution: Add user to i2c group
   ```
   sudo usermod -a -G i2c $USER
   ```
   - Log out and log back in for group changes to take effect
   - Or create udev rule: `echo 'SUBSYSTEM=="i2c", MODE="0666"' | sudo tee /etc/udev/rules.d/99-i2c-permissions.rules`

3. **Repair broken packages**: 
   - Partially installed packages (grub-pc, 32-bit library remnants) can destabilize the system
   ```
   sudo dpkg --configure -a
   sudo apt install -f -y
   sudo apt autoremove -y
   ```

4. **Reset KDE Plasma screen compositing**:
   - Open System Settings → Display and Monitor → Compositor
   - Reset to default settings or disable/enable OpenGL options
   - Alternatively, delete configuration:
   ```
   rm -rf ~/.config/kwinrc
   ```
   - Or reset via command:
   ```
   qdbus org.kde.KWin /kRestart kRestart
   ```

5. **Verify no new core dumps**: 
   ```
   systemd-coredump list
   # Should show no new cairo-dock or electra_bar.bin dumps
   ```

6. **Restart the Plasma session**:
   - Log out completely and log back in
   - Or force restart kwin:
   ```
   qdbus5 org.kde.KWin /MainWindow restart
   ```

## Pitfalls & Troubleshooting
- **Common error**: Running `cairo-dock -c` without proper KDE compositing integration causes crashes and core dumps
- **Workaround**: Use native KDE dock widgets or krandr-managed displays instead of cairo-dock if issues persist
- **I2C errors**: May indicate hardware sensor issues; monitor temperatures separately if disabling powerdevil checks
- **Package conflicts**: 32-bit library remnants from previous installs (like samba, gnome-flashback) can break 64-bit display dependencies
  - Check: `dpkg -l | grep i386` for orphaned 32-bit libraries
- **Never add PPAs or external repos** without verifying compatibility with Debian stable
- **metacity compatibility**: Note that metacity is a GNOME window manager; using GNOME-specific components on KDE Plasma can cause unexpected conflicts
- If screen goes black on restart: Use `Ctrl+Alt+F3` to access TTY, reset compositing config, then return to GUI

This skill is reusable for future KDE Plasma systems where cairo-dock integration or screen compositing malfunctions occur after configuration changes.
