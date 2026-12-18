---
name: trinity-keepassxc-merge-sync-workflow
description: Use when the user syncs, merges, or backs up KeePassXC `.kdbx` password databases across several devices and wants to avoid duplicates, "resurrected" deleted entries, or data loss. Covers UUID-based merge semantics, the `#Corbeille` (trash-group) convention, hub topology, and pre/post-merge verification with `keepassxc-cli`.
triggers: ["synchroniser mes bases .kdbx entre appareils", "fusionner deux fichiers keepass", "doublons dans keepassxc après fusion", "une entrée supprimée réapparaît après merge", "sauvegarde de mes .kdbx sur clé USB", "merge database keepassxc workflow"]
---

# KeePassXC Multi-Device Merge & Sync Workflow

## Overview

The user keeps a small number of `.kdbx` files as rolling backups on each device (1–2 weeks), merges them by opening two databases in KeePassXC (`Database ▸ Merge database…`), then copies the resulting "up to date" file to a USB key / other devices.

This workflow has **two structural failure modes** that must be designed around, not patched afterwards:

1. **Merge is UUID-based, never title/username-based.** KeePassXC compares entry UUIDs. Two entries with the same bank/login created *independently* on two devices get two different UUIDs → the merge is "innocent" and produces **twin duplicates**. This is the only source of duplicates and it is predictable.
2. **Deletions never propagate.** Merge is purely additive. If you delete an entry on device A and merge with the master, the entry **comes back from the dead** (no tombstones in the kdbx format). Redistributing that file spreads the zombie entries to every other device. This is what generates the manual cleanup noise weeks later.

Invoke this skill whenever the user asks about merging, syncing, backing up, or cleaning up KeePassXC databases across machines.

## Proven Procedure

### 1. Adopt the `#Corbeille` convention (the single most important rule)

**Never delete an entry. Move it.**

- Create a group named `#Corbeille` at the root of the database.
- Any entry to retire → drag it into `#Corbeille` instead of `Delete`.
- Effect: the entry keeps its UUID, so it is never resurrected by a merge, it never pollutes search/autocomplete, and it survives propagation to all devices.
- Purge the trash **only on the hub**, on a deliberate schedule (e.g. monthly), then redistribute:

```bash
# Inspect first
keepassxc-cli ls ~/KeePass/base.kdbx "#Corbeille"

# Purge (verify flags on your version first)
keepassxc-cli rm --help
keepassxc-cli rm -r ~/KeePass/base.kdbx "#Corbeille"
```

### 2. Fix a hub topology (never device → device)

- Designate **one** device as the master/hub. All merges happen *into* the hub copy.
- Direction of travel is always: `device → hub` (collect), then `hub → device` (distribute).
- Never merge two satellite copies together; that is how divergent histories become unrecoverable.

### 3. Rolling backups before every merge (1–2 week retention)

```bash
BK="$HOME/KeePass/backups"
mkdir -p "$BK"
cp -a "$HOME/KeePass/base.kdbx" "$BK/base-$(date +%Y%m%d-%H%M%S).kdbx"

# keep ~14 days
find "$BK" -name 'base-*.kdbx' -mtime +14 -delete
```

If the databases travel through Syncthing/Nextcloud, enable **staggered/file versioning** on the sync tool as a second safety net — a bad merge is then a rollback, not a reconstruction.

### 4. Pre-merge verification

```bash
# Revision number, history size, KDF, last modification
keepassxc-cli db-info ~/KeePass/base.kdbx

# Entry counts before merge (compare after)
keepassxc-cli db-statistics ~/KeePass/base.kdbx

# Detect existing twins (duplicate title/username pairs)
keepassxc-cli analyze -s ~/KeePass/base.kdbx | head -60
```

Also, before a big merge: **Tools ▸ Settings ▸ Database ▸ "Database history keeping items"** — raise it (default 10) so merge conflicts keep both revisions instead of being pruned.

### 5. Merge

1. Open the **hub** database.
2. `Database ▸ Merge database…` → select the incoming `.kdbx`.
3. Read the dialog summary: *new entries / updated entries / unchanged*. The "updated" count is where same-UUID conflicts were resolved (newest last-modified wins, the older revision is pushed into history).
4. **Save As** a new file (`base-YYYYMMDD.kdbx`) rather than overwriting in place.

### 6. Post-merge verification

```bash
keepassxc-cli db-statistics ~/KeePass/base-$(date +%Y%m%d).kdbx
keepassxc-cli analyze -s ~/KeePass/base-$(date +%Y%m%d).kdbx | grep -i -A3 duplicate
```

- Entry count must equal `hub_before + incoming_new`. If it grew more, you have twins from independent creation.
- Spot-check a few entries: `keepassxc-cli show -s base-YYYYMMDD.kdbx "Path/To/Entry"`.
- Only then copy to the USB key / distribute to satellites.

### 7. Preventing twins at the source

- Before creating an entry that may already exist elsewhere, search by the login/identifier, not by title.
- Use a deterministic title convention (`Banque — Identifiant`) so `analyze` flags twins immediately.
- If a twin is found: keep the one with the correct/complete data, move the other to `#Corbeille`.

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A deleted entry reappears after merge | Merge is additive; kdbx has no tombstones | `#Corbeille` convention — move, never delete |
| Two identical entries after merge | Same logical entry created independently → different UUIDs | `keepassxc-cli analyze -s`, keep one, trash the other |
| Merge wrote into the wrong file | `Merge database…` merges **into the currently open database** | Always open the hub first; Save As a dated file |
| `base.syncconflict-*.kdbx` / corrupted file | A `.kdbx` was synced while open or mid-write | Close the DB before syncing; enable KeePassXC file locking; add ignore rules for `*.syncconflict-*` |
| Password leaked in shell history | Using `keepassxc-cli … -p 'secret'` | Use the interactive prompt or `--key-file`; prefix with a space or `HISTCONTROL=ignorespace` |
| Conflict revisions lost | History limit too low | Raise "Database history keeping items" before merging |
| Merge refused / partial | Target must be a kdbx 4.x database openable by KeePassXC; convert legacy `.kdb`/kdbx 3 first (`File ▸ Save As…`) |
| "Everything is a mess weeks later" | No hub, deletions propagated, no backups | Hub topology + `#Corbeille` + dated backups + post-merge `analyze` |

**Key mental model to restate to the user:** KeePassXC merge is *not* a smart diff — it is a UUID-keyed union. Everything that looks like a bug (duplicates, zombies) is a direct consequence of that, and both are fully preventable with a trash group and a single hub.
