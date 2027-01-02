---
name: apt-pip-package-updates
description: Safely update all system (apt) packages and user-level pip packages on MakuluLinux, avoiding the classic `/bin/sh: Bad substitution` and `xargs exit 123` failures, and correctly handling pip packages whose "newer" version is not installable on the current Python.
triggers: ["update all system packages", "upgrade pip user packages", "pip3 list --outdated upgrade", "xargs exit 123 pip upgrade", "Bad substitution pip3 command"]
---

# APT + Pip Package Update Routine

## Overview
Use this when asked to "update all system packages" and/or "upgrade outdated user pip packages".
The naive one-liner

```
pip3 list --outdated --format=freeze | cut -d= -f1 | xargs -n1 pip3 install --upgrade --user
```

fails in this environment for three repeatable reasons:
1. `run_command` executes through `/bin/sh` (dash) → any bash-ism (`${var^^}`, `${var:0:1}`, `[[ ]]`) throws **`Bad substitution`**.
2. `xargs` returns **exit 123** whenever *any* child `pip install` fails (e.g. a package whose newer release is not available for the installed Python), which aborts the whole chain.
3. `pip3` may resolve to a different interpreter than `python3`, and PEP 668 "externally-managed-environment" can block `--user` installs.

This skill gives a POSIX-safe, per-package-tolerant procedure and a reporting format.

## Proven Procedure

### 1. System packages (apt)
```bash
sudo apt-get update -o Acquire::Retries=3
apt list --upgradable 2>/dev/null | grep -v '^Listing' | tee /tmp/apt-upgradable.txt
sudo apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold upgrade
apt list --upgradable 2>/dev/null | grep -v '^Listing'   # should be empty
```
- `apt-get upgrade` never removes packages or holds; if the list is still non-empty afterwards, follow with `sudo apt-get -y full-upgrade` (or `dist-upgrade`) and re-check.
- Record the contents of `/tmp/apt-upgradable.txt` for the report (0 lines = "already up to date").

### 2. Build the outdated pip list (POSIX-safe, no bash-isms)
```bash
python3 -m pip list --outdated --format=freeze 2>/dev/null | awk -F'==' '{print $1}' | tee /tmp/pip-outdated.txt
```
Use `awk -F'=='` (not `cut -d=`) so names/versions split cleanly, and always use `python3 -m pip` instead of bare `pip3`.

### 3. Upgrade each package, tolerating individual failures
Preferred (never aborts, never returns 123):
```bash
while read -r pkg; do
  [ -z "$pkg" ] && continue
  if python3 -m pip install --upgrade --user "$pkg" >/tmp/pip-$pkg.log 2>&1; then
    echo "OK    $pkg"
  else
    echo "FAIL  $pkg -> $(tail -n1 /tmp/pip-$pkg.log)"
  fi
done < /tmp/pip-outdated.txt
```
If you must use `xargs`, wrap it so failures don't propagate:
```bash
xargs -r -n1 sh -c 'python3 -m pip install --upgrade --user "$0" || echo "FAILED: $0"' < /tmp/pip-outdated.txt
```
(`-r` is mandatory: without it an empty list still invokes pip once.)

### 4. When pip says "no matching distribution found" for a listed newer version
The version shown by `--outdated` is not always installable on the running Python. Confirm before forcing:
```bash
python3 --version
python3 -m pip install "python-debian==" 2>&1 | grep -o 'from versions:.*'   # lists real candidates
python3 -m pip index versions python-debian 2>/dev/null
```
If the newest release requires a newer Python (e.g. `python-debian` 1.2.0 needs a newer CPython than the host), **pin to the highest installable version and report it as "held at current version"** — do not force-install or upgrade Python to satisfy it.

### 5. Verify and report
```bash
python3 -m pip list --outdated 2>/dev/null
python3 -m pip list --user --format=freeze 2>/dev/null | head -40
```
Report as three sections: **apt** (N upgraded / already current), **pip upgraded** (name old → new), **pip skipped** (name, reason: no matching distribution / needs newer Python / externally-managed).

## Pitfalls & Troubleshooting
- **`/bin/sh: 1: Bad substitution`** — the command ran under dash. Remove `${var^^}`, `${var:0:1}`, `${var//a/b}`, `[[ ... ]]`, arrays and process substitution. If bash features are truly needed, wrap explicitly: `bash -lc '...'`.
- **`xargs: exit 123`** — one child `pip install` failed. Either use the `while read` loop, or the `sh -c '... || echo FAILED'` wrapper. Never let a single un-upgradable package abort the batch.
- **`error: externally-managed-environment` (PEP 668)** — add `--break-system-packages` only for genuinely user-owned tools; prefer `pipx` for CLI apps or a venv for libraries. `--user` alone is also blocked on PEP 668 systems.
- **`pip3` vs `python3` mismatch** — `pip3` can belong to another interpreter; `--user` then installs into an unused `site-packages`. Always use `python3 -m pip`.
- **`~/.local/bin` not on PATH** — after upgrading CLI tools, `hash -r` or re-login; check `python3 -m site --user-base`.
- **Don't upgrade apt-managed Python packages** (e.g. `python3-*` distro modules) via pip; it desyncs dpkg. Only touch packages listed under the user site.
- **Interactive dpkg prompts** — always pass `-y` plus the `Dpkg::Options::=--force-confdef/--force-confold` pair, otherwise `apt-get upgrade` can hang waiting on a config dialog.
- **Empty outdated list** — `pip3 list --outdated` returning nothing is a valid success state; report "all user pip packages current" rather than treating it as an error.
