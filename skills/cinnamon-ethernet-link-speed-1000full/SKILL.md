---
name: cinnamon-ethernet-link-speed-1000full
description: Use when a user wants to diagnose or force an Ethernet adapter back to 1000 Mbit/s (Gigabit) full duplex, e.g. after it dropped to 100 Mbit/half duplex. Covers ethtool detection, forcing autonegotiation/advertising, EEE fixes, and persistent re-application via NetworkManager dispatcher or systemd.
triggers: ["ethernet vastzetten op 1000Mbit", "netwerkadapter herstelt naar 1Gbit", "ethernet staat op 100mbit", "ethtool speed 1000 duplex full", "programmaatje ethernet snelheid fix", "gigabit ethernet terugkrijgen na sleep/resume"]
---

# Ethernet Link Speed Fix (Force 1000 Mbit/s Full Duplex)

## Overview
Users report their wired connection "suddenly" runs at 100 Mbit/s instead of 1000 Mbit/s (often after suspend/resume, a switch reboot, a bad cable, or Energy Efficient Ethernet renegotiation). They frequently ask for a small program/script that detects the NIC and restores Gigabit.

This skill gives the exact diagnostic + repair chain and a reusable Python launcher pattern. It is a **generic OS/network task** (no desktop prefix), but the launcher script is normally dropped on the Desktop (`~/Bureaublad/`) for Cinnamon users.

Key hardware fact to remember: **1000BASE-T (Gigabit over copper) REQUIRES autonegotiation** per IEEE 802.3ab. You cannot "force speed 1000" with `autoneg off` — that will fail or drop the link. The correct move is `autoneg on` + advertise **only** 1000baseT Full, or simply re-enable full autonegotiation.

## Proven Procedure

### 1. Identify the interface and current state
```bash
# List interfaces + link state
ip -br link
nmcli device status

# Current negotiated speed / duplex / autoneg
IFACE=$(ip -o -4 route show default | awk '{print $5; exit}')   # or set manually: enp3s0, eth0
echo "IFACE=$IFACE"
sudo ethtool "$IFACE"
```
Read from output:
- `Speed: 1000Mb/s` → already fine
- `Speed: 100Mb/s` → the problem
- `Auto-negotiation: on/off`
- `Link detected: yes/no` → `no` = cable/switch/physical issue, not a driver setting
- `Supported link modes:` / `Advertised link modes:` → what the NIC can do

Also grab driver + firmware:
```bash
sudo ethtool -i "$IFACE"        # driver: r8169, e1000e, igc, alx, tg3 ...
sudo ethtool "$IFACE" | grep -i eee
sudo ethtool --show-eee "$IFACE"
dmesg | grep -iE "$IFACE|link is (up|down)" | tail -30
```

### 2. Apply the fix (runtime, immediate)
```bash
# Preferred: full autonegotiation, advertise Gigabit only
sudo ethtool -s "$IFACE" autoneg on advertise 0x20          # 0x20 = 1000baseT Full
# Equivalent explicit form (works on most drivers):
sudo ethtool -s "$IFACE" speed 1000 duplex full autoneg on

# If the link was stuck at 100M due to EEE renegotiation:
sudo ethtool --set-eee "$IFACE" eee off

# Force a renegotiation (link bounce) if settings didn't take effect:
sudo ip link set "$IFACE" down && sleep 2 && sudo ip link set "$IFACE" up
```
Advertise bitmask reference: `0x01` 10baseT-Half, `0x02` 10baseT-Full, `0x04` 100baseT-Half, `0x08` 100baseT-Full, `0x10` 1000baseT-Half, `0x20` 1000baseT-Full.
Advertise everything (default): `sudo ethtool -s "$IFACE" autoneg on`

### 3. Verify
```bash
sudo ethtool "$IFACE" | grep -E "Speed|Duplex|Auto-negotiation|Link detected"
# Real throughput test (peer must run iperf3):
iperf3 -c <peer-ip> -t 10
# Or check kernel-reported speed:
cat /sys/class/net/"$IFACE"/speed 2>/dev/null
```

### 4. Make it persistent (survives reboot / resume)
**Option A — NetworkManager dispatcher (recommended, works with NM-managed wired):**
```bash
sudo tee /etc/NetworkManager/dispatcher.d/90-eth-gigabit >/dev/null <<'EOF'
#!/bin/bash
# Re-assert 1000baseT full + disable EEE on wired links
[ "$2" = "up" ] || exit 0
case "$1" in
  en*|eth*|*0)
    /usr/sbin/ethtool --set-eee "$1" eee off 2>/dev/null
    /usr/sbin/ethtool -s "$1" autoneg on advertise 0x20 2>/dev/null
    ;;
esac
exit 0
EOF
sudo chmod 755 /etc/NetworkManager/dispatcher.d/90-eth-gigabit
sudo chown root:root /etc/NetworkManager/dispatcher.d/90-eth-gigabit
```
Also pin it in the NM profile so NM doesn't override:
```bash
nmcli -t -f NAME,TYPE connection show
sudo nmcli connection modify "<Wired profile>" 802-3-ethernet.auto-negotiate yes
sudo nmcli connection modify "<Wired profile>" 802-3-ethernet.duplex full 802-3-ethernet.speed 1000
sudo nmcli connection up "<Wired profile>"
```

**Option B — systemd oneshot service:**
```bash
sudo tee /etc/systemd/system/eth-gigabit.service >/dev/null <<'EOF'
[Unit]
Description=Force Gigabit full duplex on wired NIC
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/sbin/ethtool --set-eee enp3s0 eee off
ExecStart=/usr/sbin/ethtool -s enp3s0 autoneg on advertise 0x20

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable --now eth-gigabit.service
```

**Option C — driver module option (r8169/realtek quirks):**
```bash
echo "options r8169 aspm=0" | sudo tee /etc/modprobe.d/r8169.conf
sudo update-initramfs -u   # Debian/MakuluLinux; use update-dracut-initramfs on Fedora-ish
```

### 5. Reusable launcher script pattern (what the user asked for)
Create `~/Bureaublad/ethernet_fix.py` — a small CLI/GUI that detects the NIC, shows current speed, and re-applies 1000Mbit full with root privileges:

```python
#!/usr/bin/env python3
"""Ethernet Fix - herstel 1000 Mbit/s full duplex."""
import re, subprocess, shutil, sys

def sh(cmd, root=False):
    full = (["pkexec"] + cmd) if root else cmd
    return subprocess.run(full, capture_output=True, text=True)

def get_iface():
    out = sh(["bash", "-c", "ip -o -4 route show default | awk '{print $5; exit}'"]).stdout.strip()
    if out:
        return out
    out = sh(["bash", "-c", "ls /sys/class/net | grep -E '^(en|eth)' | head -1"]).stdout.strip()
    return out or None

def info(iface):
    r = sh(["ethtool", iface])
    if r.returncode != 0:
        return {}
    d = {}
    for key, pat in [("speed", r"Speed:\s*(\S+)"), ("duplex", r"Duplex:\s*(\S+)"),
                     ("autoneg", r"Auto-negotiation:\s*(\S+)"),
                     ("link", r"Link detected:\s*(\S+)")]:
        m = re.search(pat, r.stdout)
        d[key] = m.group(1) if m else "?"
    return d

def fix(iface):
    sh(["ethtool", "--set-eee", iface, "eee", "off"], root=True)
    r = sh(["ethtool", "-s", iface, "autoneg", "on", "advertise", "0x20"], root=True)
    if r.returncode != 0:   # driver rejected bitmask -> explicit form
        r = sh(["ethtool", "-s", iface, "speed", "1000", "duplex", "full", "autoneg", "on"], root=True)
    if r.returncode != 0:
        print("FOUT:", (r.stderr or r.stdout).strip()); return False
    sh(["bash", "-c", f"ip link set {iface} down; sleep 2; ip link set {iface} up"], root=True)
    return True

def main():
    iface = get_iface()
    if not iface:
        sys.exit("Geen ethernet-interface gevonden.")
    if shutil.which("ethtool") is None:
        sys.exit("ethtool ontbreekt: sudo apt install ethtool")
    print(f"Interface : {iface}")
    print("Voor      :", info(iface))
    if fix(iface):
        print("Na        :", info(iface))

if __name__ == "__main__":
    main()
```
```bash
chmod +x ~/Bureaublad/ethernet_fix.py
python3 ~/Bureaublad/ethernet_fix.py
```
For a GUI variant use `tkinter` + the same functions, and launch with `pkexec python3 ...` so ethtool gets root. Add a `.desktop` file in `~/.local/share/applications/` with `Exec=pkexec python3 /home/alfabetieders/Bureaublad/ethernet_fix.py` if a menu entry is wanted.

## Pitfalls & Troubleshooting
- **`ethtool: command not found`** → `sudo apt install ethtool`.
- **`Cannot get wake-on-lan settings: Operation not permitted` / `Change link settings failed`** → not root; prefix with `sudo` or `pkexec`.
- **`ethtool -s ... speed 1000` → "Invalid argument"** → Gigabit copper cannot be forced with `autoneg off`. Use `autoneg on advertise 0x20`, or `speed 1000 duplex full autoneg on`.
- **`Not supported` / `no support for advertising`** → the NIC/driver doesn't allow restricting advertisement (common with some `alx`, virtual NICs, USB adapters). Fall back to plain `autoneg on` and fix the physical layer instead.
- **Speed stays 100 Mb/s after forcing** → almost always physical: damaged/unterminated Cat5e cable (only 2 of 4 pairs wired), a switch port capped at 100 Mbit, or an old patch panel. Test with a known-good Cat5e/Cat6 cable and a different switch port. Gigabit needs all 4 pairs.
- **`Link detected: no`** → no carrier at all; check cable, switch, and `sudo ip link set <if> up`, plus rfkill/BIOS "onboard LAN" setting.
- **Drops back to 100 Mbit after suspend/resume** → EEE + ASPM. Disable EEE persistently (`ethtool --set-eee <if> eee off` in the dispatcher script) and consider `options r8169 aspm=0`.
- **NetworkManager overwrites your ethtool setting** → also set `802-3-ethernet.auto-negotiate yes` (and optionally speed/duplex) on the NM profile, otherwise NM re-applies its own values on reconnect.
- **Interface name surprises** (`enp3s0`, `ens5`, `wlp...`) → never hardcode `eth0`; resolve via `ip -o -4 route show default` or `nmcli device status`.
- **Virtual machines / containers** → the "NIC" is virtio-net/veth and speed is meaningless; `ethtool` reports `Speed: Unknown!` / `10000Mb/s`. Don't try to force it.
- **Don't confuse link speed with throughput** → a 1000 Mb/s link can still be slow due to DNS, MTU, WiFi interference on another interface, or ISP caps. Verify with `iperf3` on the LAN before blaming the NIC.
