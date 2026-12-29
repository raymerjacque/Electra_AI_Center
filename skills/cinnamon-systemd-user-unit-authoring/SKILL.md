---
name: cinnamon-systemd-user-unit-authoring
description: Author, validate, and install a minimal systemd **user** unit file (e.g. `electra-bench-ping.service`) and interpret `systemd-analyze verify` output without being misled by unrelated third-party unit warnings.
triggers: ["write a systemd user unit file", "systemd-analyze verify a .service", "create electra-bench-ping.service", "systemctl --user enable a custom service", "unit file validation failing or noisy"]
---

# Systemd User Unit Authoring & Verification

## Overview
Use this skill whenever a task asks to create a systemd unit (especially a **user** unit) in the working directory, validate it with `systemd-analyze verify`, and/or install it into the user manager. It covers the minimal valid unit skeleton, the correct verify invocation for user units, and — most importantly — how to separate *your* unit's real errors from ambient noise produced by unrelated system units (e.g. `anydesk.service` legacy `/var/run` PIDFile warnings) that `systemd-analyze verify` will happily print.

This is a generic OS/backend task — **no desktop prefix applies**.

## Proven Procedure

### 1. Minimal valid user unit
```bash
cat > ./electra-bench-ping.service <<'EOF'
[Unit]
Description=Electra Benchmark Ping Service
Documentation=man:systemd.service(5)

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/echo hello

[Install]
WantedBy=default.target
EOF
```
Rules that must be satisfied or `verify` complains:
- `ExecStart=` **must** use an absolute path (`/bin/echo`, not `echo`).
- `[Install]` is only meaningful with a `WantedBy=` (or `RequiredBy=`) target. For **user** units use `default.target` (or `multi-user.target`); `multi-user.target` also works in user scope but `default.target` is idiomatic.
- A one-shot command like `/bin/echo hello` should be `Type=oneshot` + `RemainAfterExit=yes`, otherwise systemd flags it as a service that exits immediately.

### 2. Validate
```bash
# Validate in the user-manager context (correct for user units):
systemd-analyze --user verify ./electra-bench-ping.service

# Or plain path validation (works, but resolves against system paths):
systemd-analyze verify ./electra-bench-ping.service
```
Filter the noise so only your unit's diagnostics remain:
```bash
systemd-analyze --user verify ./electra-bench-ping.service 2>&1 \
  | grep -Ei 'electra-bench-ping|error|failed' || echo "OK: no issues in electra-bench-ping.service"
```
Check the exit status explicitly — `verify` returns non-zero on hard errors, but warnings alone still print text:
```bash
systemd-analyze --user verify ./electra-bench-ping.service >/tmp/verify.log 2>&1
echo "exit=$?"; cat /tmp/verify.log
```

### 3. Install and run (only if the user wants it live)
```bash
mkdir -p ~/.config/systemd/user
install -m 0644 ./electra-bench-ping.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start electra-bench-ping.service
systemctl --user status electra-bench-ping.service --no-pager
journalctl --user -u electra-bench-ping.service --no-pager -n 20
systemctl --user enable electra-bench-ping.service     # optional
```
To make it start at boot without an active login session:
```bash
loginctl enable-linger "$USER"
```

### 4. Report accurately
State clearly: (a) the unit file was written and (b) whether `verify` reported any issue **attributable to that unit**. Do not present unrelated third-party unit warnings as a failure of the requested task.

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `verify` prints `/etc/systemd/system/anydesk.service:9: PIDFile= references a path below legacy directory /var/run/...` | `systemd-analyze verify` loads the whole unit graph and echoes warnings from **unrelated installed units**. This is not an error in your file. | Ignore for the current task, or grep the output for your unit name. If asked to fix it: `sudo sed -i 's#/var/run/#/run/#' /etc/systemd/system/anydesk.service && sudo systemctl daemon-reload`. |
| `Failed to parse load unit: Unit name electra-bench-ping.service is not valid` | Filename lacks `.service`, or contains uppercase/underscores. | Keep lowercase, hyphenated, with the `.service` suffix. |
| `Unknown key name 'ExecStart' in section 'Unit'` | Section headers misplaced or a directive pasted under the wrong `[...]` block. | Keep `[Unit]`/`[Service]`/`[Install]` strictly separated; no stray blank-line indentation. |
| `Executable is not absolute: echo` | Relative `ExecStart`. | Use `/bin/echo` (verify with `command -v echo`). |
| `Unit is not referenced by any install target` / enable does nothing | Missing `WantedBy=` in `[Install]`. | Add `WantedBy=default.target` for user units. |
| `Failed to connect to bus` / `Failed to get D-Bus connection` | Running `systemctl --user` over `sudo su` or in a non-graphical/non-login shell without `XDG_RUNTIME_DIR`. | Run as the logged-in user; if needed `export XDG_RUNTIME_DIR=/run/user/$(id -u)`. |
| Unit works interactively but never starts at boot | User manager isn't running at boot. | `loginctl enable-linger "$USER"`. |
| `verify` says nothing but the service fails at runtime | `verify` is static analysis only; it does not execute `ExecStart`. | Confirm with `systemctl --user start` + `journalctl --user -u <unit>`. |
| Re-reading the file you just wrote | Wasted tool call. | Trust the heredoc you wrote; only re-read if an external edit is suspected. |
