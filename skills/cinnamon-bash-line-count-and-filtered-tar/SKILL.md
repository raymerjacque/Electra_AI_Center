---
name: cinnamon-bash-line-count-and-filtered-tar
description: Use when asked to count total lines across a set of files matching a pattern (recursively) and/or to build a compressed archive containing only that filtered subset of files (excluding other types). Provides the exact `find -print0 | xargs` and `tar --null -T -` pipelines plus the trailing-newline and directory-entry pitfalls.
triggers: ["count total lines across all .txt files", "write line count to a file", "tar.gz only .txt files exclude .log", "archive only specific file extensions recursively", "backup just the text notes folder"]
---

# Bulk Line Count + Filtered tar.gz Archive

## Overview
Handles the common request: *"Count the total lines in every file of type X under a directory, write the integer somewhere, and archive only those files (excluding type Y)."*

Two non-obvious details make this fail silently if done naively:
1. `wc -l` counts **newlines**, not lines — a file whose last line has no trailing newline is undercounted when you `cat` files together.
2. `tar -czf out.tar.gz ./notes` pulls in **everything** (including `.log`), and `tar --exclude` alone still records **directory entries** in the archive.

Invoke this skill for any "count lines in matching files" or "archive only matching files" task. This is a generic CLI task — no desktop prefix applies.

## Proven Procedure

### 1. Collect the exact file list (files only, NUL-safe)
```bash
find ./notes -type f -name '*.txt' -print0 > /tmp/txtlist.nul
```
`-type f` is what keeps directories (e.g. `./notes/sub/`) out of later steps.

### 2. Count total lines
Newline-based count (fast, standard):
```bash
count=$(find ./notes -type f -name '*.txt' -print0 | xargs -0 cat -- | wc -l)
printf '%s\n' "$count" > ./txt_count.txt
```

Exact count that also credits a final line **without** a trailing newline:
```bash
count=$(find ./notes -type f -name '*.txt' -exec awk 'END{print NR+0}' {} + | paste -sd+ | bc)
printf '%s\n' "$count" > ./txt_count.txt
```
(`awk 'END{print NR}'` treats a last unterminated line as a record; `xargs -0 cat | wc -l` would merge it with the next file's first line and lose one.)

### 3. Build the archive containing ONLY those files
```bash
find ./notes -type f -name '*.txt' -print0 \
  | tar --null --no-recursion -czf ./notes_backup.tar.gz -T -
```
- `--null` + `-T -` reads the NUL-delimited file list from stdin (safe for spaces/newlines in names).
- `--no-recursion` guarantees no directory entries are added.
- If you must start from a whole tree and filter instead, put `--exclude` **before** the archive operand:
  ```bash
  tar --exclude='*.log' --exclude='*.tmp' -czf ./notes_backup.tar.gz ./notes
  ```

### 4. Verify before reporting
```bash
tar -tzf ./notes_backup.tar.gz     # must list only *.txt paths
cat ./txt_count.txt                # must be a bare integer
```

### One-liner variant
```bash
find ./notes -type f -name '*.txt' -print0 \
  | tee /dev/stderr | xargs -0 cat -- | wc -l > ./txt_count.txt
```
Prefer the explicit two-step form; `tee /dev/stderr` is only for eyeballing the member list.

## Pitfalls & Troubleshooting
- **Archive contains `.log` files** → `--exclude` was placed after `-f` or the pattern was quoted wrong. GNU tar matches `--exclude` patterns against the stored member name; use `--exclude='*.log'` (single quotes, shell must not expand it) and place it before `-czf`.
- **Archive contains directory entries (`./notes/`, `./notes/sub/`)** → you archived a directory instead of a file list. Use `find -type f -print0 | tar --null --no-recursion -T -`.
- **Count off by one** → last line of a file lacks a trailing newline. Use the `awk 'END{print NR+0}'` variant.
- **`wc -l` output has leading spaces / "total" word** → you used `xargs wc -l` (prints per-file lines plus a total). Always pipe through `cat | wc -l`, or strip with `awk '{s+=$1} END{print s}'`.
- **`tar: Cannot stat: No such file or directory`** → unquoted glob expanded by the shell, or filenames with spaces passed unquoted. Use `-print0` / `--null` / `-T -`.
- **Empty result set** → `xargs -0 cat` with no input still runs `cat` and blocks on stdin; add `xargs -0 -r` (GNU) or guard with `[ -n "$(find ... -print -quit)" ]`.
- **Relative paths in archive** → members are stored relative to the current directory (`./notes/a.txt`). If the consumer expects `a.txt` at the archive root, `cd ./notes && tar --null --no-recursion -czf ../notes_backup.tar.gz -T -`.
