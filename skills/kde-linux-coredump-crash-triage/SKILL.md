---
name: kde-linux-coredump-crash-triage
description: Use when a desktop crash alert fires (e.g. "Electra AI: Crash Detected", "crash detected" notify-send, unexpected logout/dock/panel death) and you must find which process actually crashed, why, and whether it is still running. Covers systemd-coredump attribution traps, X-authorization autostart races, and GLib SIGTRAP false positives.
triggers: ["Electra AI crash detected alert", "investigate crash alert on desktop", "coredumpctl find real crashing process", "cairo-dock or panel keeps crashing", "Authorization required but no authorization protocol specified"]
---

# Linux Coredump & Desktop Crash Alert Triage

## Overview
Desktop "crash detected" alerts (including the Electra AI crash monitor) are usually **mis-attributed**. systemd-coredump records the *cgroup unit* that owns the process, not the binary that died. An app launched from a terminal (or autostarted into a terminal session) gets blamed on `gnome-terminal-server.service`, `konsole.service`, `user@.service`, etc.

This skill gives the exact sequence to (1) find the real crashing binary, (2) classify the signal (real segfault vs. GLib fatal-log SIGTRAP vs. X-auth race), (3) verify current health, and (4) stop the recurrence.

## Proven Procedure

### 1. Enumerate recent core dumps
```bash
coredumpctl list --no-pager | tail -25
# or, if the coredumpctl cache is empty:
ls -lt --time-style=long-iso /var/lib/systemd/coredump/ | head -20
cat /proc/sys/kernel/core_pattern   # must be |/usr/lib/systemd/systemd-coredump ...
```

### 2. Read the RIGHT fields — never trust `UNIT:`
```bash
coredumpctl info <PID> --no-pager
```
Interpret:
- `Unit:` → the **cgroup/session unit** (often `gnome-terminal-server.service`, `app-*.scope`, `user@1000.service`). **Not the culprit.**
- `EXE:` / `CMDLINE:` / `Process ... (PID ...) signal SIGSEGV` → **the real culprit.**
- `Boot:` / timestamp → correlate with session restarts.

### 3. Correlate with the journal around the crash window
```bash
journalctl -b --no-pager --since "19:30" --until "19:45" \
  | grep -iE 'segfault|core-dump|systemd-coredump|trap|abort|CRITICAL|WARNING'
journalctl -b --no-pager -u 'gnome-session*' -u 'plasma-*' | tail -40
```
Look for the ordering: session target stop → autostart burst → crash.

### 4. Classify the failure mode
| Symptom in journal | Real cause | Fix |
|---|---|---|
| `Authorization required, but no authorization protocol specified` / `cannot open display :0` | App autostarted **before X/XWayland auth was ready** | Add autostart delay + display wait (step 6) |
| `SIGSEGV` inside `libgldi.so.*`, `libGL.so.*`, `libEGL.so.*` | GL/compositor issue in a dock/panel | Restart with software GL or disable 3D renderer |
| `SIGTRAP` + `GLib-GObject-CRITICAL` / `..._log_location` | **Not a crash** — GLib fatal-log trap on a non-fatal warning | Ignore/suppress; fix the underlying warning |
| `SIGABRT` from `assert`/`abort()` | App self-abort (usually the X-auth path above) | Same as row 1 |

### 5. Verify current health before "fixing" anything
```bash
systemctl --user status electra-dbus.service electra-atspi.service --no-pager
systemctl status electra-dbus.service electra-atspi.service --no-pager
pgrep -a electra_bar.bin
pgrep -a cairo-dock
ps -o pid,etime,pcpu,cmd -p $(pgrep -d, -f 'cairo-dock|electra_bar' 2>/dev/null) 2>/dev/null
```
If the process is running with sane `etime` and low `%CPU`, the alert is **stale** — do not restart healthy services.

### 6. Fix the autostart X-authorization race
```bash
ls -l ~/.config/autostart/ /etc/xdg/autostart/ | grep -iE 'electra|cairo-dock'
cat ~/.config/autostart/cairo-dock.desktop
```
Wrap the launcher so it waits for X auth instead of racing:
```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/wait-x-then.sh <<'EOF'
#!/bin/bash
# wait until X is accepting connections, then exec the real command
for i in $(seq 1 30); do
  if xset q >/dev/null 2>&1; then exec "$@"; fi
  sleep 1
done
exec "$@"
EOF
chmod +x ~/.local/bin/wait-x-then.sh
```
Then in the `.desktop` file:
```ini
Exec=/home/USER/.local/bin/wait-x-then.sh cairo-dock
X-GNOME-Autostart-Delay=5
```
(For KDE, also set `X-KDE-autostart-after=panel`.)

### 7. Restart a crashed dock/app cleanly
```bash
pkill -f cairo-dock; sleep 1
nohup cairo-dock >/dev/null 2>&1 &          # normal
cairo-dock -c >/dev/null 2>&1 &             # config/troubleshoot mode
LIBGL_ALWAYS_SOFTWARE=1 cairo-dock >/dev/null 2>&1 &   # if libgldi segfaults
```

### 8. Clear stale dumps so the alert stops re-firing
```bash
sudo rm -f /var/lib/systemd/coredump/core.*
coredumpctl --no-pager list | tail -5      # confirm empty
```
Optionally cap retention in `/etc/systemd/coredump.conf`:
```ini
[Coredump]
ProcessSizeMax=2G
ExternalSizeMax=2G
MaxUse=500M
```
then `sudo systemctl restart systemd-coredump 2>/dev/null; systemctl daemon-reload`.

### 9. Find who emits the alert (to silence false positives)
```bash
grep -rl "Crash Detected" ~/.local/bin /usr/local/bin /opt 2>/dev/null
grep -rl "notify-send" ~/.config/autostart ~/.local/bin 2>/dev/null
```
Add a filter so it only alerts on the *real* unit/binary, not on session-scoped cgroups.

## Pitfalls & Troubleshooting
- **Do not restart `gnome-terminal-server.service` / `user@.service`** because the alert named it. That kills the user session. Always resolve `EXE:`/`CMDLINE:` first.
- **`sudo systemctl mask <unit>` can fail** with `Failed to mask unit: File '/etc/systemd/system/<unit>' already exists`. Do not retry blindly — inspect and remove the stale file instead:
  ```bash
  ls -l /etc/systemd/system/<unit>
  sudo systemctl unmask <unit>
  sudo rm -f /etc/systemd/system/<unit> && sudo systemctl daemon-reload
  ```
- **`coredumpctl list` empty but a crash definitely happened**: dumps may be size-capped or `Storage=none`. Check `/etc/systemd/coredump.conf` and `journalctl -t systemd-coredump`.
- **SIGTRAP is not a segfault.** GLib's `g_log` fatal handler raises SIGTRAP; treating it as a crash wastes time. Read the `CRITICAL`/`WARNING` line above the trap.
- **Multiple PIDs for one app** (e.g. `electra_bar.bin` 20242/20243) is normal when a respawn watchdog is active — verify with `systemctl --user list-units | grep -i electra` before declaring a crash loop.
- **Crash loops at login only** (not at manual start) ⇒ almost always the X-auth/`DISPLAY` race, not a code bug. Fix ordering, not the binary.
- Never `sudo` a user-session query; use `systemctl --user` / `journalctl --user -b` for user units, plain forms for system units.
