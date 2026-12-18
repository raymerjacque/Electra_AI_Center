---
name: keepassxc-multi-device-sync
description: Use when the user wants to sync a KeePassXC (.kdbx) database between several devices (PC, Android, iOS, other PCs) or asks about timestamped database filenames, MTP/phone mounts, or sync conflicts. Covers the canonical-filename rule, Syncthing/Nextcloud setup, MTP pitfalls, and conflict recovery.
triggers: ["synchroniser keepassxc", "sync keepass database between devices", "keepass.kdbx on android", "syncthing keepassxc", "keepassxc sync conflict", "keepassxc sur téléphone et pc", "sync password database phone pc"]
---

# KeePassXC Multi-Device Sync

## Overview

Syncing a KeePassXC database across devices is a **practical problem with a hard constraint**: a `.kdbx` file is a single binary blob with no merge capability. Any setup that produces *multiple copies* (timestamped filenames, MTP/phone mounts, careless conflict handling) will silently diverge and lose entries.

Invoke this skill when the user asks to sync KeePassXC with a phone, tablet, another PC, or a cloud folder — or when they mention having several dated copies of the same `.kdbx`.

**Two non-negotiable rules to state up front:**

1. **One canonical filename, everywhere, forever.** `keepass.kdbx`. Never `keepass_2026-12-16.kdbx`. Timestamped names guarantee divergence: each device creates its own dated copy, both sync "successfully", and neither contains the other's additions. KeePassXC gives no warning.
2. **Never edit the database directly on an MTP mount** (`/media/*/android/`, `gvfs-mtp`, `jmtpfs`). MTP has no file locking, no atomic `rename()`, no inotify. KeePassXC writes a `.kdbx.lock` next to the DB and saves via atomic rename — both fail or silently no-op on MTP.

## Proven Procedure

### 1. Diagnose the current situation

```bash
# Is that path an MTP mount? (fstype mtpfs / gvfsd-mtp = DO NOT USE)
findmnt -T /media/$USER/android/OT -o TARGET,SOURCE,FSTYPE

# Find all copies of the database and their real timestamps/sizes
find /home /media /run/media -iname '*.kdbx' -printf '%T+ %10s %p\n' 2>/dev/null | sort

# Verify a candidate DB is readable before touching anything
keepassxc-cli db-info /path/to/keepass.kdbx
```

If several dated copies exist, **pick the newest complete one as the source of truth**, open it in KeePassXC, and confirm the entry count matches expectations before proceeding.

### 2. Establish a single canonical local copy

Never sync from `/media/...`. Move the DB into a real filesystem path:

```bash
mkdir -p ~/Sync/Passwords
cp -a /path/to/keepass_2026-12-16.kdbx ~/Sync/Passwords/keepass.kdbx
chmod 600 ~/Sync/Passwords/keepass.kdbx
keepassxc-cli db-info ~/Sync/Passwords/keepass.kdbx   # sanity check
```

Then point KeePassXC at `~/Sync/Passwords/keepass.kdbx` (File → Open Database). Keep the old dated copies as an archive **outside** the synced folder.

### 3. Choose the sync backend

| Backend | Linux | Android | iOS | Notes |
|---|---|---|---|---|
| **Syncthing** (recommended) | `syncthing` | Syncthing-Fork | Syncthing (limited) | P2P, no cloud account, offline-capable, built-in versioning |
| **Nextcloud** | `nextcloud-client` | Nextcloud app | Nextcloud app | Needs a server; good if you already run one |
| **rsync/SSH** | `rsync` | Termux | — | Manual, no conflict detection — avoid for kdbx |
| **MTP / USB cable** | gvfs | — | — | ❌ Never for direct editing |

### 4. Syncthing setup (Linux side)

```bash
sudo apt update && sudo apt install -y syncthing
systemctl --user enable --now syncthing.service
systemctl --user status syncthing.service
# GUI: http://127.0.0.1:8384
```

In the GUI:
1. **Add Folder** → Path `~/Sync/Passwords`, Folder ID `keepass`, Label `Passwords`.
2. Folder type **Send & Receive** on every device.
3. **Sharing**: tick the other devices.
4. **File Versioning** → *Staggered File Versioning* (e.g. keep 30 days). **This is the correct replacement for timestamped filenames** — history is kept by Syncthing, not by renaming the database.
5. **Advanced → Ignored Patterns**, add:

```
(?i)\.kdbx\.lock
(?i)\.tmp$
(?i)~syncthing~
(?i)\.sync-conflict-.*
```

### 5. Mobile side

- **Android**: install **Syncthing-Fork** (F-Droid/Play, the maintained fork) + **KeePassDX**. Grant Syncthing-Fork "Ignore battery optimizations" and enable *Run on boot*; Android will otherwise kill it and sync stops silently.
- **iOS**: Syncthing app + **Strongbox** or **KeePassium** (iOS sync only works while the app is foregrounded).

### 6. Verify the loop actually closes

```bash
# Add a harmless test entry on the PC, save, then check it lands on the phone
syncthing cli config folders list          # folder IDs + state
syncthing cli show connections             # connected?
syncthing cli errors                       # any sync errors?
```

Then edit on the phone, save, and confirm the change appears on the PC. **Do not declare success until a round-trip edit has been observed on both ends.**

### 7. Operating discipline (tell the user)

- Save + **lock** the database before the device goes to sleep; an unlocked DB on two devices at once is how conflicts are born.
- One edit session at a time. If you edited offline on two devices, expect a conflict file.
- Keep the Syncthing staggered versioning as the backup mechanism — not manual dated copies.

## Pitfalls & Troubleshooting

**"It says synced but my new entries are missing."**
Classic timestamped-filename divergence. Two files with different names = two independent databases. Collapse to one canonical `keepass.kdbx` and re-sync; then manually merge the orphaned entries from the stale copy.

**Conflict files appear (`keepass.sync-conflict-2026....kdbx`).**
Do not delete blindly. Open both in KeePassXC, compare entry trees, merge the missing entries into the canonical DB, save, lock, then delete the conflict file on **all** devices (or let Syncthing propagate the deletion).

**Database won't open / "file is locked" after a sync.**
A stale `.kdbx.lock` was synced or left behind. Close KeePassXC, then `rm ~/Sync/Passwords/keepass.kdbx.lock` and reopen. Add the ignore pattern from step 4 so it never syncs again.

**Sync stops working on Android overnight.**
Doze/battery optimization killed Syncthing-Fork. Whitelist it, enable persistent notification, disable battery optimization.

**Database on an exFAT/FAT32 USB stick or SD card.**
No POSIX permissions, unreliable locking, Syncthing misbehaves. Always copy to a real filesystem first.

**User insists on keeping the DB on the phone's internal storage via MTP.**
Refuse direct editing. The only safe pattern is: pull the file off the MTP mount to a local path, edit, push back — and even then Syncthing-Fork on the phone is strictly better.

**Never** suggest `git` as the primary sync for `.kdbx`: binary blobs produce unresolvable merge conflicts and the full history of an encrypted password DB lives forever in the repo.
