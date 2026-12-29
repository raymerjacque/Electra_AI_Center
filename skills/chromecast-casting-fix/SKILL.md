---
name: chromecast-casting-fix
description: Troubleshoot and fix Chromecast casting discovery and connectivity issues on Linux by restarting avahi-daemon (mDNS) and configuring firewall rules for port 5353/udp.
triggers: ["chromecast not showing", "cannot cast to chromecast", "casting devices not found", "avahi mDNS chromecast", "ufw blocking chromecast"]
---

# Chromecast Casting Fix

## Overview
This skill resolves issues where Chromecast devices are not discoverable or cannot receive casts on MakuluLinux. It addresses mDNS discovery via avahi-daemon and firewall rules that block multicast DNS (port 5353/udp) and Chromecast data ports.

## Proven Procedure
1. Restart and verify avahi-daemon:
   ```bash
   sudo systemctl restart avahi-daemon
   sudo systemctl status avahi-daemon
   ```
2. Ensure avahi-daemon starts on boot:
   ```bash
   sudo systemctl enable avahi-daemon
   ```
3. Configure UFW firewall to allow mDNS discovery:
   ```bash
   sudo ufw allow 5353/udp
   ```
4. (Optional) Allow Chromecast data/control ports:
   ```bash
   sudo ufw allow 8008/tcp
   sudo ufw allow 8009/tcp
   ```
5. Reload the firewall:
   ```bash
   sudo ufw reload
   ```
6. Test casting from a browser or casting-enabled application.

## Pitfalls & Troubleshooting
- If avahi-daemon is not installed: `sudo apt install avahi-daemon`
- If UFW is inactive: `sudo ufw enable`
- Ensure the computer and Chromecast are on the same network/subnet.
- Router AP/client isolation can block discovery; disable client isolation on the Wi-Fi router if casting still fails.
- If using firewalld or nftables instead of UFW, create equivalent rules for 5353/udp and Chromecast TCP ports.
