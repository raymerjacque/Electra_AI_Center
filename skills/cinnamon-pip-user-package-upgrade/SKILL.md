---
name: cinnamon-pip-user-package-upgrade
description: Use when asked to update all system packages and refresh user-level Python (pip3) packages, especially when the naive `pip3 list --outdated | xargs pip3 install --upgrade` pipeline fails with `pip3` exit 1 or `xargs` exit 123. Covers APT non-interactive upgrade, PEP 668 externally-managed-environment workarounds, per-package error tolerance, and a clean "what was updated" report.
triggers: ["update all system packages", "upgrade pip packages", "pip3 list --outdated", "update user python packages", "apt update and upgrade plus pip", "xargs exit 123 pip upgrade"]
---

# Pip User Package Upgrade (with APT System Update)

## Overview

This skill performs a full system package refresh (APT) **and** upgrades outdated **user-installed** Python packages, then reports exactly what changed.

It exists because the "obvious" one-liner is fragile on MakuluLinux/Debian-family systems:

```bash
# FRAGILE — do not use as-is
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1 | xargs -n1 pip3 install --upgrade --user
```

Known failure modes recorded from prior sessions:

| Symptom | Root cause |
|---|---|
| `pip3` exits `1` | PEP 668 *externally-managed-environment* guard, or a single package failing aborts the whole `xargs` run |
| `xargs` exits `123` | `xargs` returns 123 whenever **any** child invocation exits non-zero — one bad package poisons the batch |
| Silent no-op | `xargs` without `-r` runs the command once with empty stdin when nothing is outdated |
| Distro packages clobbered | `pip3 install --upgrade` overwrites `python3-*` packages owned by APT (e.g. `numpy`), breaking `apt`/desktop tooling |

Invoke this skill for any "update everything" request that includes Python packages, or when a previous pip/xargs upgrade attempt errored.

## Proven Procedure

### Step 0 — Snapshot state (needed for the final report)

```bash
# APT: capture what will change
sudo apt update -qq
apt list --upgradable 2>/dev/null | tail -n +2 | tee /tmp/apt-upgradable.txt | wc -l

# Pip: capture outdated user packages BEFORE upgrading
pip3 list --outdated --format=freeze 2>/dev/null | tee /tmp/pip-outdated-before.txt
```

`pip3 list --outdated --format=freeze` emits `name==current (latest)` lines; `cut -d= -f1` yields clean package names.

### Step 1 — Non-interactive APT upgrade

Always force the non-interactive frontend so no debconf prompt hangs the session:

```bash
sudo DEBIAN_FRONTEND=noninteractive apt upgrade -y \
  -o Dpkg::Options::="--force-confdef" \
  -o Dpkg::Options::="--force-confold"
```

If `0 upgraded, 0 newly installed`, the system is already current — say so and move on to pip.

### Step 2 — Detect the pip environment (PEP 668 check)

```bash
python3 -m pip --version
ls /usr/lib/python3*/EXTERNALLY-MANAGED 2>/dev/null && echo "PEP668 GUARD PRESENT"
python3 -m pip config list 2>/dev/null
```

If the guard is present, `--user` alone is rejected with *"externally-managed-environment"*. Add `--break-system-packages` (user-scope only — never system-wide) or set the env var for the run:

```bash
export PIP_BREAK_SYSTEM_PACKAGES=1
```

### Step 3 — Filter out APT-owned packages (prevents breakage)

```bash
cut -d= -f1 /tmp/pip-outdated-before.txt | while read -r pkg; do
  if dpkg -S "python3-$(echo "$pkg" | tr '-' '_')" >/dev/null 2>&1 \
     || dpkg -l "python3-$pkg" 2>/dev/null | grep -q '^ii'; then
    echo "SKIP (apt-owned): $pkg"
  else
    echo "$pkg"
  fi
done > /tmp/pip-upgrade-list.txt
cat /tmp/pip-upgrade-list.txt
```

### Step 4 — Upgrade one-by-one with per-package error tolerance

This is the key fix for `xargs` exit 123: **never** let one failure abort the batch, and never let `xargs` propagate 123.

```bash
: > /tmp/pip-upgraded.log
: > /tmp/pip-failed.log

while read -r pkg; do
  [ -z "$pkg" ] && continue
  if out=$(python3 -m pip install --upgrade --user --break-system-packages "$pkg" 2>&1); then
    new=$(python3 -m pip show "$pkg" 2>/dev/null | awk '/^Version:/{print $2}')
    echo "OK   $pkg -> ${new:-?}" | tee -a /tmp/pip-upgraded.log
  else
    echo "FAIL $pkg" >> /tmp/pip-failed.log
    echo "$out" | tail -3
  fi
done < /tmp/pip-upgrade-list.txt

echo "--- failures: $(wc -l < /tmp/pip-failed.log) ---"
```

If you must keep the `xargs` form, make it non-fatal:

```bash
cut -d= -f1 /tmp/pip-outdated-before.txt \
  | xargs -r -n1 sh -c 'python3 -m pip install --upgrade --user --break-system-packages "$0" || true'
```

`-r` prevents the empty-stdin no-op; `|| true` inside `sh -c` prevents exit 123.

### Step 5 — Verify and report

```bash
# Nothing outdated should remain (excluding intentionally skipped apt-owned ones)
pip3 list --outdated --format=freeze 2>/dev/null

# Confirm the dependency-resolver warning caused no real breakage
python3 -m pip check
```

Report in this shape:

```
APT:   N packages upgraded (or "already current — 0 upgraded")
Pip:   upgraded M user packages
       - pkg-a 1.2.3 → 1.3.0
       - pkg-b 0.8.0 → 0.9.0
Skipped (apt-owned): pkg-c
Failures: none
Verification: pip3 list --outdated empty; pip check clean
```

## Pitfalls & Troubleshooting

- **`xargs: exit 123`** — purely a consequence of a child command failing. Use the `while read` loop (Step 4) or wrap in `sh -c '... || true'`. Do not retry the same pipeline; it will fail identically.
- **`pip3: exit 1` with "externally-managed-environment"** — add `--break-system-packages` **together with** `--user`. Never drop `--user`; system-wide pip installs are what actually break APT-managed Python.
- **`pip3: exit 1` with "Could not find a version that satisfies the requirement"** — offline/no index, or the package name is a distro alias. Check `pip3 download` connectivity, then skip that package and continue.
- **`ERROR: pip's dependency resolver does not currently take into account all the packages that are installed`** — benign warning, not a failure. Confirm with `python3 -m pip check`; if clean, report it as benign and proceed.
- **`numpy` / `piper-tts` / `httpx` upgrades** — these are common in the local-voice/AI stack. Upgrade them individually and re-run `pip3 check` afterwards; a resolver conflict here can break TTS tooling.
- **Never `pip3 install --upgrade` a package that `dpkg -S` shows as APT-owned** (e.g. `python3-numpy`). It desyncs the distro package and can break `apt` operations and desktop components.
- **Running as root** — `--user` installs go to `/root/.local`, not the user's home. Run pip steps as the normal user; only the APT step needs `sudo`.
- **Hung session** — always use `DEBIAN_FRONTEND=noninteractive` for APT and `--no-input` / `-q` for pip in automated runs.
- **Empty outdated list** — `xargs` without `-r` still executes the command once with no arguments, which can error. The `-r` flag or the `[ -z "$pkg" ] && continue` guard handles this.
