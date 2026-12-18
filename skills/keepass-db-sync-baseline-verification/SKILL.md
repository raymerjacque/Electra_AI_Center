---
name: keepass-db-sync-baseline-verification
description: Use when a user wants to establish a clean, verified baseline of a KeePass/kdbx (or any critical single-file) database that must stay byte-identical across several devices, or needs to prove/disprove that copies have diverged before syncing or merging.
triggers: ["mes copies keepass sont identiques sur tous les appareils", "sync kdbx database between devices without divergence", "verify keepass.kdbx checksum before copying", "establish baseline kdbx before multi-device sync", "detect which device modified the password database"]
---

# KeePass / kdbx Multi-Device Sync Baseline Verification

## Overview
When a password database (`*.kdbx`, `*.key`, `*.csv` export, or any single-file source of truth) is moved manually between machines (USB stick, MTP/Android, SD card, shared folder), the biggest risk is **silent divergence**: one device opens the file, KeePass auto-saves, and from that moment every copy is a different revision. MTP transfers can also truncate a file with **no error message**, producing a database that only fails when opened.

This skill gives the verified procedure to:
1. Prove that all copies are byte-identical **before** declaring a baseline.
2. Create the canonical baseline safely.
3. Detect afterwards which device drifted and how.

Invoke it whenever the user says "c'est la dernière version, identique sur tous les appareils", "je veux une base propre avant de synchroniser", or reports a corrupted / out-of-date KeePass file.

## Proven Procedure

### 1. Never trust "identical" — checksum both ends of the transfer
On the **sending** device (buffer the copy):
```bash
cd /path/to/folder
sha256sum keepass.kdbx > keepass.kdbx.sha256
```
On the **receiving** device (verify before opening anything):
```bash
sha256sum -c keepass.kdbx.sha256
```
- `keepass.kdbx: OK` → bit-for-bit identical, safe to use.
- `FAILED open or read` / `FAILED` → **do not open the file**, re-copy it.

Fast byte-level comparison of two local copies (no checksum file needed):
```bash
cmp -s copyA.kdbx copyB.kdbx && echo "IDENTICAL" || echo "DIVERGED"
ls -l copyA.kdbx copyB.kdbx        # size mismatch = instant proof of truncation
```

### 2. Verify all devices at once with a manifest
On each device, in the folder holding the database:
```bash
sha256sum keepass.kdbx > MANIFEST.$(hostname).sha256
```
Then compare the single hash line across devices (this is the only real proof of alignment):
```bash
sha256sum keepass.kdbx | cut -d' ' -f1
```
All devices must print the **same** hash. One differing character = one device has already written to its copy.

### 3. Inspect the database without writing to it (read-only)
Opening the DB in the GUI can trigger an auto-save on close, which bumps the revision and destroys the baseline. Use the CLI for inspection:
```bash
# Header + statistics (revision number, history entries, groups/entries count)
keepassxc-cli db-info keepass.kdbx

# Read a single entry without saving anything
keepassxc-cli show keepass.kdbx "Path/To/Entry"

# List groups only (no modification)
keepassxc-cli ls keepass.kdbx /
```
A higher **revision / history count** on one device is the fingerprint of the device that edited the file.

### 4. Freeze the baseline
```bash
mkdir -p ~/Baselines
cp -a keepass.kdbx ~/Baselines/keepass-$(date +%F).kdbx
chmod 444 ~/Baselines/keepass-$(date +%F).kdbx          # read-only: prevents accidental writes
sha256sum ~/Baselines/keepass-$(date +%F).kdbx >> ~/Baselines/BASELINE.sha256
```
Re-verify the whole baseline history at any time:
```bash
cd ~/Baselines && sha256sum -c BASELINE.sha256
```

### 5. Safe transfer hygiene (USB / MTP)
```bash
sync                       # flush caches BEFORE unplugging — critical on MTP/Android
udisksctl unmount -b /dev/sdX1 2>/dev/null; udisksctl power-off -b /dev/sdX
```
For repeated transfers prefer checksum-aware sync over manual copy:
```bash
rsync -avc --progress /src/keepass.kdbx /mnt/target/    # -c compares by checksum, not mtime/size
```

### 6. Recovery if divergence is detected
```bash
# Identify the oldest/known-good copy, then overwrite the drifted ones from it
cp -a ~/Baselines/keepass-YYYY-MM-DD.kdbx /path/to/drifted/keepass.kdbx
sha256sum -c keepass.kdbx.sha256
```
Never "merge" two diverged kdbx files by hand — restore the baseline and re-apply the lost entries manually.

## Pitfalls & Troubleshooting
- **`sha256sum -c` says FAILED but the file opens fine** → the copy is still corrupt (KeePass tolerates trailing garbage in some cases). Re-copy; never keep it.
- **Sizes match but hashes differ** → same length, different content: a real edit happened (KeePass re-encrypts the whole file on save). Treat as divergence.
- **Hash differs by one device only** → that device is the writer. Make it the canonical device or force it to pull the baseline instead.
- **MTP/Android copies silently truncated** → always `sync` before unplug and always run `sha256sum -c` on the phone side (Termux: `sha256sum -c keepass.kdbx.sha256`).
- **GUI auto-save bumps the revision** → open with `keepassxc-cli` for inspection, or disable *Database → Save on exit* / auto-save while establishing a baseline.
- **`keepassxc-cli: command not found`** → `sudo apt install keepassxc` (Debian/MakuluLinux); on other distros `pacman -S keepassxc` / `dnf install keepassxc`.
- **Two devices edited the same entry** → no automatic merge; restore baseline, re-enter the change, then re-issue a new baseline + new `BASELINE.sha256` line.
- **Don't put the `.sha256` file inside the synced folder if it will be copied along** — keep manifests in `~/Baselines/` or name them per-host (`MANIFEST.$(hostname).sha256`) to avoid overwriting the reference.
