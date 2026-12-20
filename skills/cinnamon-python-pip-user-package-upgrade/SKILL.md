---
name: cinnamon-python-pip-user-package-upgrade
description: Use when updating user-level Python packages with pip3 on MakuluLinux/Debian trixie, especially when the pipeline exits with code 123, hits PEP 668 "externally-managed-environment", or when you must verify that nothing actually changed. Covers the safe apt + pip3 upgrade sequence and how to report accurate results.
triggers: ["update all system packages and pip packages", "pip3 list --outdated upgrade user packages", "pip3 install --upgrade --user fails or exits 123", "externally-managed-environment error on Debian trixie"]
---

# Python / pip3 User Package Upgrade (MakuluLinux / Debian trixie)

## Overview
This skill covers the full "update everything" routine on MakuluLinux AI-OS (Debian trixie base):
1. Refreshing and upgrading APT system packages.
2. Upgrading **user-installed** Python packages via pip3.

The pip half is where the non-obvious problems live: Debian trixie enforces **PEP 668 (externally-managed-environment)**, `xargs` returns exit code **123** for reasons that look like failures but aren't, and running the command under `sudo` silently installs into `/root/.local` instead of the user's home. This skill gives a verified, idempotent procedure and an accurate reporting method.

## Proven Procedure

### 1. System packages (APT)
```bash
sudo apt update
sudo apt upgrade -y
```
Capture the "what changed" evidence **before** it scrolls away:
```bash
# What was upgradable at all
apt list --upgradable 2>/dev/null

# Authoritative record of what the last transaction did
sudo tail -n 60 /var/log/apt/history.log
```
A clean, already-current system reports:
`Upgrading: 0, Installing: 0, Removing: 0, Not Upgrading: 0`

> Note: `apt` prints `WARNING: apt does not have a stable CLI interface.` — this is informational, **not** an error. Use `apt-get` in scripts if the warning is undesirable.

### 2. User pip packages
Run **as the desktop user, never with sudo**:
```bash
# List outdated user packages (names only)
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1
```

Upgrade them in one batch (faster and safer than `xargs -n1`):
```bash
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1 \
  | xargs -r pip3 install --upgrade --user --break-system-packages
```

If you must keep the literal task pipeline, wrap it so the exit code is meaningful:
```bash
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1 \
  | xargs -r -n1 pip3 install --upgrade --user --break-system-packages
echo "pip_exit=$?"
```

### 3. Verify the post-state (do not trust exit codes alone)
```bash
# Anything still outdated?
pip3 list --outdated --format=freeze 2>/dev/null | wc -l

# Dry-run proof that pip considers everything current
pip3 install --upgrade --user --break-system-packages --dry-run \
  $(pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1) 2>/dev/null | grep -i "would install"
```
No `Would install ...` lines ⇒ all user packages are current.

### 4. Reporting
Report three separate facts, not one:
- APT: repos resolved, and the `Upgrading/Installing/Removing/Not Upgrading` counts.
- pip: number of outdated packages before and after.
- Any non-zero exit code, with its **actual cause** (see Pitfalls) rather than guessing.

## Pitfalls & Troubleshooting

**`error: externally-managed-environment` (PEP 668)**
Debian trixie blocks system-wide pip installs. For user installs add `--break-system-packages`. Never work around this with `sudo pip3` — it corrupts distro-managed Python modules.

**Exit code 123 from the pip pipeline — usually NOT a real failure**
`xargs` exits **123** when *any* invoked command exits non-zero. In an "everything is already up to date" run this is commonly triggered by:
- A single package that pip refuses to upgrade (PEP 668, or a distro-owned package).
- A **broken pipe**: if the pipeline contains `head -N` and a later stage (e.g. `wc -l`) closes the stream early, the writer dies with SIGPIPE and the shell reports 123/141.

Diagnose before reporting a failure:
```bash
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1 | wc -l   # is the list even non-empty?
```
If the list is empty or the dry-run shows no `Would install` lines, the 123 is an artifact — state that explicitly instead of claiming the update failed.

**`sudo` + `--user` installs to the wrong home**
`sudo pip3 install --user` writes to `/root/.local/lib/python3.x/site-packages`, invisible to the desktop user. Drop `sudo` entirely; `--user` needs no privileges.

**`xargs` runs with an empty argument list**
Use `xargs -r` (`--no-run-if-empty`) so pip isn't invoked with zero packages when nothing is outdated.

**`xargs -n1` is slow**
One pip process per package. Prefer a single `xargs pip3 install --upgrade ...` invocation; only fall back to `-n1` if one bad package must not block the rest.

**`pip3 list --outdated` needs network**
Behind a captive portal or offline, it silently returns nothing (stderr suppressed by `2>/dev/null`). Verify connectivity before concluding "nothing to upgrade".

**Packages installed in `~/.local` shadowing system ones**
After upgrading, `~/.local/bin` must be on `PATH` for CLI entry points to resolve to the user copy:
```bash
echo "$PATH" | tr ':' '\n' | grep -n ".local/bin"
```

**Do not confuse `apt upgrade` with `apt full-upgrade`**
`apt upgrade` will not remove packages to satisfy new dependencies. If the report shows held-back packages, re-run with `sudo apt full-upgrade -y` and say so in the report.
