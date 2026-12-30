---
name: systemd-user-unit-verify
description: Authoring and validating systemd unit files (especially user units) with `systemd-analyze verify`, and correctly separating warnings about YOUR unit from unrelated noise emitted by other units on the host.
triggers: ["write a systemd unit file", "systemd-analyze verify", "validate a .service file", "create a systemd user unit", "ExecStart unit not working", "systemd unit syntax check"]
---

# Systemd Unit Authoring & Verification

## Overview
Use this skill whenever a task asks to create a `.service` / `.socket` / `.timer` unit file and then validate it (typically with `systemd-analyze verify`).

Two things routinely waste time here:
1. **Wrong install location / wrong scope** — a *user* unit lives in `~/.config/systemd/user/` and must be verified with `--user`; a *system* unit lives in `/etc/systemd/system/` and needs root.
2. **`systemd-analyze verify` is noisy** — it loads the *entire* unit graph of the host and prints warnings for **other, pre-existing units** (e.g. third-party daemons like `anydesk.service` complaining about legacy `/var/run/` PIDFile paths). Those messages are **not** about your unit and must never be reported as a failure of your file.

## Proven Procedure

### 1. Choose the correct location
| Scope | Path | Verify command |
|---|---|---|
| User unit | `~/.config/systemd/user/<name>.service` | `systemd-analyze --user verify <path>` |
| System unit | `/etc/systemd/system/<name>.service` | `sudo systemd-analyze verify <path>` |

For a local/scratch file in the CWD, `systemd-analyze verify ./file.service` works, but the unit is only *installed* once copied into one of the paths above.

### 2. Minimal valid user unit
```bash
mkdir -p ~/.config/systemd/user
cat > ./electra-bench-ping.service <<'EOF'
[Unit]
Description=Electra bench ping
After=network.target

[Service]
Type=oneshot
ExecStart=/bin/echo hello

[Install]
WantedBy=default.target
EOF
```
Rules that cause the most verify failures:
- `ExecStart=` **must** be an absolute path (`/bin/echo`, not `echo`).
- `[Install]` is required if you intend to `systemctl --user enable` it; `WantedBy=default.target` for user units (`multi-user.target` for system units).
- No tabs, no trailing junk, section headers exactly `[Unit]`, `[Service]`, `[Install]`.

### 3. Verify and isolate YOUR unit's output
```bash
# Full output (for the record)
systemd-analyze --user verify ./electra-bench-ping.service 2>&1 | tee /tmp/verify.log

# Isolate only lines that concern the unit you wrote
grep -iE 'electra-bench-ping' /tmp/verify.log || echo "NO DIAGNOSTICS FOR electra-bench-ping.service"
```
Interpretation:
- **No lines mentioning your unit** → your unit is clean. Any other lines are pre-existing host noise.
- Lines mentioning your unit → fix and re-run.

### 4. Install & smoke-test (only if asked to run it)
```bash
cp ./electra-bench-ping.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start electra-bench-ping.service
systemctl --user status electra-bench-ping.service --no-pager
journalctl --user -u electra-bench-ping.service -n 20 --no-pager
```

### 5. Reporting
Report the **actual captured output**, state explicitly which lines belong to your unit and which are unrelated host warnings, and only then mark the task complete. Never declare a unit "valid" from an inference — quote the verify output.

## Pitfalls & Troubleshooting
- **Unrelated warnings misattributed to your unit.** `anydesk.service:9: PIDFile= references a path below legacy directory /var/run/...` (and similar) come from third-party units already installed on the system. They appear on *every* `systemd-analyze verify` run. Filter with `grep` on your unit name before drawing conclusions.
- **`systemd-analyze verify` exits non-zero even when your unit is fine** — because of those foreign warnings. Do not treat exit status alone as pass/fail; parse the text.
- **`Failed to connect to bus` / `User systemd is not running`** — you're in a session without a user manager (SSH without systemd session, container, root shell). Use `sudo systemd-analyze verify` for system units, or `XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user ...`.
- **`Unit lacks [Install] section`** — add `[Install]` with `WantedBy=`; harmless for `oneshot` units you never enable, but verify flags it.
- **`Executable is not absolute` / `Command not found`** — use `/usr/bin/...` or `/bin/...`; resolve with `command -v <binary>`.
- **Editing an installed unit without `daemon-reload`** — changes silently ignored; always `systemctl --user daemon-reload` (or `systemctl daemon-reload` for system units) after editing.
- **`/var/run` vs `/run`** — `/var/run` is a symlink to `/run`; modern units should reference `/run/...` directly. If you author a `PIDFile=`, use `/run/`.
- **Re-running the same verify repeatedly** produces identical output; if the first run already gave you the real result, don't loop — filter, report, and move on.
