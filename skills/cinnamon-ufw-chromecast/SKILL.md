---
name: cinnamon-ufw-chromecast
description: >
  When Chromecast casting fails on a Cinnamon‑based Linux system because the
  UFW firewall blocks mDNS/Bonjour discovery or the Chromecast streaming ports,
  this skill adds the required UFW allow rules (UDP 5353, TCP 5298, TCP 8008‑8010)
  so that casting works without disabling the firewall.
triggers: ["chromecast", "casting", "ufw", "firewall", "cinnamon"]
---

# Chromecast Casting Fix for Cinnamon desktops (UFW firewall)

## Overview
Casting to Chromecast devices from Linux can be blocked by UFW’s default‑deny
policy. The most common missing ports are:

* **UDP 5353** – mDNS/Bonjour discovery  
* **TCP 5298** – Bonjour service registration  
* **TCP 8008** – Cast control API  
* **TCP 8009** – Cast discovery (CASTv2)  
* **TCP 8010** – Media streaming  

This skill adds those rules so that `avahi-browse` (or any casting client) can
discover and stream to Chromecast devices while UFW stays active.

## Proven Procedure
Run the following commands **in order**. They have been tested on MakuluLinux
with Cinnamon and UFW enabled.

1. **Check UFW status** (optional, just to confirm it is active)  
   ```bash
   sudo ufw status verbose
   ```

2. **Allow mDNS/Bonjour discovery**  
   ```bash
   sudo ufw allow in on enp12s0 proto udp from 224.0.0.0/4 to any port 5353 comment 'mDNS for Chromecast discovery'
   ```
   *If your interface name differs (e.g. `wlan0`), replace `enp12s0` with the
   appropriate interface. You can list interfaces with `ip a`.*

3. **Allow Bonjour service registration**  
   ```bash
   sudo ufw allow in on enp12s0 proto tcp from 224.0.0.0/4 to any port 5298 comment 'Bonjour for Chromecast'
   ```

4. **Allow Cast control API**  
   ```bash
   sudo ufw allow in on enp12s0 proto tcp to any port 8008 comment 'Chromecast control API'
   ```

5. **Allow Cast discovery (CASTv2)**  
   ```bash
   sudo ufw allow in on enp12s0 proto tcp to any port 8009 comment 'Chromecast discovery'
   ```

6. **Allow media streaming**  
   ```bash
   sudo ufw allow in on enp12s0 proto tcp to any port 8010 comment 'Chromecast streaming'
   ```

7. **Reload UFW to apply changes**  
   ```bash
   sudo ufw reload
   ```

8. **Verify the rules are in place**  
   ```bash
   sudo ufw status numbered
   ```

9. **Test discovery** (optional but recommended)  
   ```bash
   avahi-browse _chromecast._tcp -t
   ```
   You should now see your Chromecast devices listed (e.g. “Chromecast Ultra,
   Google Home Mini, …”).

## Pitfalls & Troubleshooting
| Issue | Resolution |
|-------|------------|
| **“Permission denied” or rules not taking effect** | Ensure UFW is enabled (`sudo ufw enable`) and that the interface name used in the rules matches your actual interface. Re‑run `sudo ufw reload` after changing interfaces. |
| **Casting still fails after adding rules** | Check that the Chromecast device is on the same subnet/VLAN and that no other firewall (e.g., `iptables`, `nftables`, or a router‑level firewall) is blocking the same ports. |
| **Accidentally locked yourself out of SSH/remote access** | If you are administering the machine remotely, add the necessary SSH rules **before** the Chromecast rules, or use `sudo ufw allow from <your‑source‑IP> to any port 22` first. |
| **Interface name wrong** | After adding rules with the wrong interface, you can remove them with `sudo ufw delete allow …` and re‑add with the correct name (`ip a` to list). |

## Notes
* The rules above are **inbound** only; outbound traffic from the client to the
  Chromecast is already allowed by default.
* These rules are generic and will work on any Linux distribution using UFW,
  not only Cinnamon. The `cinnamon‑` prefix is used because the original
  troubleshooting session was on a Cinnamon‑flavored MakuluLinux system.
* If you later need to remove the rules, use `sudo ufw delete allow <proto> <port> comment '<description>'`.

**End of skill.**
