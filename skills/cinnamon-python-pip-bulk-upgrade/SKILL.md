---
name: cinnamon-python-pip-bulk-upgrade
description: Bulk-updates user-level Python packages with pip3 on PEP 668 "externally-managed-environment" systems (Debian/MakuluLinux), handling the pip exit 1 and xargs exit 123 failures, and pairs it with a full apt system upgrade report.
triggers: ["update all system packages", "upgrade pip packages", "pip3 list --outdated", "externally managed environment error", "break-system-packages"]
---

# Python Pip Bulk Upgrade (PEP 668 Safe) + System Package Update

## Overview
Use this when asked to "update all system packages" and/or refresh outdated user-installed Python packages.

Two independent problems are solved here:
1. **apt** — full `apt update && apt upgrade` with a clean report of what changed.
2. **pip3** — bulk upgrade of outdated user packages. On modern Debian-based systems (including MakuluLinux) pip is *externally managed* (PEP 668), so plain `pip3 install --upgrade --user` fails with `error: externally-managed-environment` (exit 1), and the common one-liner using `xargs` aborts with **exit 123** as soon as a single package fails to build.

The reliable approach is a **per-package loop with error tolerance** plus `--break-system-packages`, never a bare `xargs` pipeline.

## Proven Procedure

### 1. System packages (apt)
```bash
sudo apt update
sudo apt -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" upgrade
# Report
apt list --upgradable 2>/dev/null | tail -n +2
grep -E "^(Inst|Upgrade)" /var/log/apt/history.log | tail -20
```
If nothing is pending, `apt upgrade` reports `0 upgraded, 0 newly installed` — that is a success, not an error.

### 2. Enumerate outdated pip packages (robust)
```bash
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1
```
`--format=freeze` emits `name==version`, so `cut -d= -f1` yields bare names. (JSON alternative: `pip3 list --outdated --format=json | python3 -c "import json,sys;print(' '.join(p['name'] for p in json.load(sys.stdin)))"`)

### 3. Upgrade with a tolerant loop (NOT xargs)
```bash
mapfile -t PKGS < <(pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1)
echo "Outdated: ${#PKGS[@]}"
FAILED=()
for p in "${PKGS[@]}"; do
  echo "=== $p ==="
  pip3 install --upgrade --user --break-system-packages --no-cache-dir "$p" \
    || FAILED+=("$p")
done
echo "FAILED: ${FAILED[*]:-none}"
```
This keeps going after individual failures and produces an explicit failure list for the report.

### 4. Verify
```bash
pip3 list --outdated
```

### 5. Handle source-build failures (e.g. libvirt-python)
Packages that compile C extensions need build deps:
```bash
sudo apt install -y build-essential python3-dev libvirt-dev pkg-config
pip3 install --upgrade --user --break-system-packages libvirt-python
```
If the headers are unavailable/offline, leave the package pinned and report it as "skipped — missing build dependency".

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `error: externally-managed-environment` (exit 1) | PEP 668 guard in `/usr/lib/python3*/EXTERNALLY-MANAGED` | Add `--break-system-packages`. `--user` alone does **not** bypass it. |
| `xargs: command exited with status 123` | xargs propagates failure if *any* child command fails | Replace the pipeline with the `for` loop above; never use `xargs` for this. |
| `pip3: command not found` | pip not installed | `sudo apt install -y python3-pip python3-venv` |
| `Failed building wheel for X` / missing `.h` file | Missing `-dev` headers | Install the matching `*-dev` + `python3-dev` + `build-essential`, then retry. |
| `ReadTimeoutError` / SSL error | Network/proxy | Retry, or `pip3 install --timeout 60 --retries 3`. |
| Warning: "The script X is installed in '~/.local/bin' which is not on PATH" | Cosmetic | `export PATH="$HOME/.local/bin:$PATH"` |
| Disk full during install | pip cache + build dirs | Use `--no-cache-dir`; `pip3 cache purge`. |

**Safety rules**
- Never run `pip3 install --break-system-packages` **as root into `/usr`** — it can overwrite distro-managed modules (`python3-apt`, `dbus-python`, `gi`, etc.) and break apt/desktop tooling. Always use `--user` (installs to `~/.local/lib/python3.x/site-packages`, which shadows system copies).
- Skip distro-owned packages when upgrading; verify with `dpkg -S $(python3 -c "import <mod>,f;print(f.__file__)")` if unsure.
- Do not upgrade `pip`/`setuptools` itself with `--break-system-packages` unless required.

**Report format to return to the user:** apt result (N upgraded / already up to date), pip count outdated → upgraded, and an explicit list of any packages skipped with the reason.
