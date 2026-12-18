---
name: kde-pip-user-package-upgrade
description: Use when asked to update all system packages AND refresh user-level Python (pip3) packages on MakuluLinux/Electra. Covers the correct `pip list --outdated` syntax (the `--format=freeze` + `--outdated` combination fails), safe xargs/loop upgrade patterns, and the system build dependencies required to compile psycopg2, PyAudio, PyGObject and similar source-only wheels.
triggers: ["update all system packages", "upgrade pip user packages", "pip3 list --outdated", "pip3 install --upgrade --user", "system update and python package refresh", "outdated python packages"]
---

# Pip User Package Upgrade (+ System Package Update)

## Overview
A recurring maintenance task: refresh APT system packages, then upgrade **user-installed** Python packages (`pip3 ... --user`). The naive one-liner used in prompts is broken on modern pip and will fail twice:

1. `pip3 list --outdated --format=freeze` → `ERROR: List format 'freeze' cannot be used with the --outdated option.`
2. `... | xargs -n1 pip3 install --upgrade --user` → `exit 123` (xargs propagates the child's non-zero exit; one failing package aborts the whole batch).

This skill gives the verified replacement pipeline plus the APT build-dependency set needed because several popular packages (psycopg2, PyAudio, PyGObject) ship **no wheels** for the host Python and must be compiled from source.

Not desktop-specific — applies to Cinnamon, KDE, XFCE, GNOME, MATE, etc.

## Proven Procedure

### 1. System packages (APT)
```bash
sudo apt update
sudo DEBIAN_FRONTEND=noninteractive apt upgrade -y \
  -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold"
sudo apt autoremove -y
```
Capture the summary for the report:
```bash
apt list --upgradable 2>/dev/null | tail -n +2 | wc -l   # should be 0 after upgrade
```

### 2. Snapshot installed versions BEFORE upgrading (for the "what was updated" report)
```bash
pip3 list --format=freeze 2>/dev/null | sort > /tmp/pip_before.txt
wc -l /tmp/pip_before.txt
```

### 3. List outdated packages — CORRECT syntax
`--outdated` only supports `columns`, `json`, or the default table. Use JSON (most reliable) or awk:

```bash
# Preferred: JSON
pip3 list --outdated --format=json 2>/dev/null \
  | python3 -c "import sys,json;[print(p['name']) for p in json.load(sys.stdin)]" \
  | tee /tmp/pip_outdated.txt

# Alternative: table parsing (skips the 2 header lines)
pip3 list --outdated 2>/dev/null | awk 'NR>2 && NF>=3 {print $1}' > /tmp/pip_outdated.txt

cat /tmp/pip_outdated.txt
```
If the file is empty → nothing to do, report "zero outdated pip packages".

### 4. Install build dependencies FIRST (required for source-only packages)
Do this before upgrading, otherwise psycopg2 / PyAudio / PyGObject fail with
`pg_config executable not found`, `PortAudio audio I/O library not specified`, or
`Could not find function "g_irepository_require"`.

```bash
sudo apt install -y build-essential python3-dev python3-setuptools python3-wheel \
  pkg-config git \
  libpq-dev libpq5 postgresql-client \
  portaudio19-dev libasound2-dev \
  libcairo2-dev libgirepository1.0-dev libgirepository-2.0-dev \
  libffi-dev libssl-dev libxml2-dev libxslt1-dev zlib1g-dev \
  meson ninja-build
```
Notes:
- `libgirepository-2.0-dev` is needed for **PyGObject ≥ 3.50** (GObject-Introspection 2.x); `libgirepository1.0-dev` covers older 3.4x builds. Install both if unsure.
- Verify toolchain presence: `which pg_config pkg-config meson ninja`.

### 5. Upgrade the outdated user packages
Upgrade in **one** pip invocation (lets pip resolve dependencies together) rather than one-by-one:

```bash
if [ -s /tmp/pip_outdated.txt ]; then
  python3 -m pip install --upgrade --user $(tr '\n' ' ' < /tmp/pip_outdated.txt)
fi
```

If a single package blocks the batch, fall back to a resilient loop (never bare `xargs -n1`):
```bash
while read -r pkg; do
  [ -z "$pkg" ] && continue
  echo "=== $pkg ==="
  python3 -m pip install --upgrade --user "$pkg" || echo "FAILED: $pkg"
done < /tmp/pip_outdated.txt
```
If you must use xargs, guard it: `xargs -r -n1 sh -c 'pip3 install --upgrade --user "$0" || true'`.

### 6. Handle PEP 668 "externally-managed-environment"
If pip refuses with `error: externally-managed-environment`:
```bash
python3 -m pip install --upgrade --user --break-system-packages <pkgs>
```
(Only for `--user` installs; never use it against system site-packages.)

### 7. Force source rebuild when a stale/incompatible wheel is picked up
```bash
python3 -m pip install --upgrade --user --no-binary :all: --no-cache-dir PyGObject psycopg2 PyAudio
```

### 8. Verify and report
```bash
pip3 list --format=freeze 2>/dev/null | sort > /tmp/pip_after.txt
diff /tmp/pip_before.txt /tmp/pip_after.txt      # shows old → new versions
pip3 list --outdated 2>/dev/null | tail -n +3    # should be empty
```
Report: APT packages upgraded (or "already up to date"), each pip package with `old → new` version, any build deps installed, and any packages that failed.

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ERROR: List format 'freeze' cannot be used with the --outdated option.` | pip ≥ 21 forbids `--outdated --format=freeze` | Use `--format=json` or the default table + `awk 'NR>2'` |
| `xargs: exited with status 123` | xargs propagates child failure; one bad package kills the batch | Use the `while read` loop with `|| echo FAILED`, or `xargs -r ... || true` |
| `pg_config executable not found` | psycopg2 built from source without libpq | `sudo apt install -y libpq-dev` then retry |
| `PortAudio audio I/O library not specified` | PyAudio source build | `sudo apt install -y portaudio19-dev libasound2-dev` |
| `Could not find function "g_irepository_require"` / girepository errors | PyGObject 3.50+ needs GI 2.x | `sudo apt install -y libgirepository-2.0-dev meson ninja-build` |
| `error: externally-managed-environment` | Debian/Makulu PEP 668 guard | Add `--break-system-packages` (user installs only) |
| `pip3` upgrades the wrong Python | `pip3` may point to a non-default interpreter | Always use `python3 -m pip` |
| Upgrade "succeeds" but old version still reported | Cached wheel or `~/.local` shadowing system copy | `--no-cache-dir --force-reinstall --no-binary :all:` |
| Packages installed to `~/.local` shadow APT-managed ones | Mixed system/user installs | Check `python3 -m pip list --user`; remove duplicates with `--user` uninstall |
| apt hangs on config-file prompt | Interactive dpkg conffile dialog | `DEBIAN_FRONTEND=noninteractive` + `--force-confdef --force-confold` |

**Never** run `pip3 install --upgrade` against system packages without `--user`/`--break-system-packages` awareness — it can break APT-managed Python tooling (Nemo/Cinnamon extensions, mintupdate, etc.).
