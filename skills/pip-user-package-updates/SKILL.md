---
name: pip-user-package-updates
description: Use when updating all system packages plus user-level Python (pip) packages, especially when `pip3 list --outdated --format=freeze` fails or `xargs` exits 123. Provides the verified JSON-based outdated-package detection and safe `--user` upgrade loop.
triggers: ["update all system packages and pip packages", "upgrade outdated python packages", "pip3 list --outdated format freeze error", "pip3 install --upgrade --user all outdated"]
---

# Pip User Package Updates (with APT system update)

## Overview
Handles the common "update everything" request: refresh APT system packages, then upgrade **user-installed** Python packages. The naive one-liner

```bash
pip3 list --outdated --format=freeze 2>/dev/null | cut -d= -f1 | xargs -n1 pip3 install --upgrade --user
```

**always fails** on modern pip: `--outdated` does not support the `freeze` format, so the pipeline produces empty input and `xargs` returns exit 123. This skill documents the verified replacement.

## Proven Procedure

### 1. System packages (APT)
```bash
sudo apt update && sudo apt upgrade -y
```
Capture the summary line (`N upgraded, M newly installed, K to remove`) for the report.

### 2. Detect outdated user pip packages — use JSON, not freeze
Valid `--format` values with `--outdated` are `columns`, `json` (and legacy text). `freeze` is **rejected**.

```bash
pip3 list --outdated --format=json 2>/dev/null
```

Machine-readable extraction (robust, no awk/cut fragility):
```bash
OUTDATED=$(python3 -c "import json,subprocess;print(' '.join(p['name'] for p in json.loads(subprocess.run(['pip3','list','--outdated','--format=json'],capture_output=True,text=True).stdout)))")
echo "Outdated: $OUTDATED"
```

Simple text fallback if python parsing is unwanted:
```bash
pip3 list --outdated 2>/dev/null | awk 'NR>2 {print $1}'
```

### 3. Upgrade in one batch (faster and safer than `xargs -n1`)
```bash
if [ -n "$OUTDATED" ]; then
  python3 -m pip install --upgrade --user $OUTDATED
else
  echo "All user pip packages are up to date."
fi
```
Prefer `python3 -m pip` over bare `pip3` to guarantee the pip matches the interpreter that owns the user site-packages.

### 4. Verify
```bash
pip3 list --outdated 2>/dev/null   # should print only the header rows
python3 -m pip list --user --outdated
```

### 5. Report
List each package as `name oldversion -> newversion` (pip prints `Attempting uninstall` / `Successfully installed name-X.Y.Z` lines — parse those for the before/after versions).

## Pitfalls & Troubleshooting
- **`ERROR: List format 'freeze' cannot be used with the --outdated option.`** → Use `--format=json` (or plain text + `awk 'NR>2'`). Never combine `--outdated` with `freeze`.
- **`xargs` exit 123** → Means a child command exited non-zero, usually because the input list was empty or a package name was malformed. Guard with `[ -n "$OUTDATED" ]` and batch the install instead of `-n1`.
- **`error: externally-managed-environment` (PEP 668)** → On newer Debian/Makulu bases, `pip3 install --user` may be blocked. Options: `python3 -m pip install --upgrade --user --break-system-packages <pkgs>`, or install into a venv / use `pipx` for CLI tools. Do **not** run pip with `sudo` when using `--user` (it writes to root's site-packages).
- **`--user` + `sudo` conflict** → `sudo pip3 install --user` installs into `/root/.local`, not the user's. Always run user-level pip upgrades as the normal user.
- **Permission denied on `~/.local`** → Check ownership: `sudo chown -R $USER:$USER ~/.local` if a previous sudo run corrupted it.
- **Packages that fail to upgrade** (e.g. build backends needing compilation) → Upgrade them individually and read the error; skip and report rather than aborting the whole batch.
- **APT prompts / held packages** → Use `DEBIAN_FRONTEND=noninteractive sudo apt upgrade -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold"` to avoid interactive config-file dialogs.
