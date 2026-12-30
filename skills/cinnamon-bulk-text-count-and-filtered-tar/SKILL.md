---
name: cinnamon-bulk-text-count-and-filtered-tar
description: Use when asked to count total lines across a set of files matching a pattern (e.g. all `.txt` under a directory) and/or to build a gzipped tar archive containing only that filtered subset while excluding other file types. Provides the exact `find` + `wc -l` + `tar --null -T` pipeline that avoids the common "archive grabbed everything" and "wc printed a filename / padded number" mistakes.
triggers: ["count total lines across all .txt files", "write line count to a file", "tar.gz only .txt files exclude .log", "backup only certain file types from a folder", "bulk line count and filtered archive"]
---

# Bulk Text Line Count & Filtered Tar Archive

## Overview
Handles two-part file tasks that appear frequently in benchmark/automation prompts:

1. Sum the **total number of lines** across every file matching a pattern (recursively) under a directory and write the bare integer to an output file.
2. Create a **gzipped tarball** containing **only** the matching files, explicitly excluding other extensions (e.g. `.log`).

This is a generic CLI/file-operations task — no desktop environment involvement — so it is not DE-prefixed. Invoke it whenever a prompt says "count the total lines across all X files under DIR", "write that integer to FILE", or "archive only X files, exclude Y".

## Proven Procedure

Assume the working directory is the task root (e.g. `/tmp/electra_bench_cmd_XXXX/`) and the target folder is `./notes`.

### 1. Inspect first (cheap sanity check)
```bash
cd "$TASK_ROOT"
find ./notes -type f | sort
find ./notes -type f -name '*.txt' | sort
```
Confirm how many `.txt` files exist and that the `.log` files are separate.

### 2. Count total lines across all `.txt` files
```bash
find ./notes -type f -name '*.txt' -print0 \
  | xargs -0 cat -- 2>/dev/null \
  | wc -l | tr -d ' ' > ./txt_count.txt
```
- `cat` on multiple files concatenates them, so `wc -l` gives the **summed** line count, not per-file counts.
- `tr -d ' '` strips any leading padding some `wc` implementations emit.
- Use `xargs -0` (not `$(...)`) so filenames with spaces survive.

Alternative one-liner that avoids `cat` entirely:
```bash
find ./notes -type f -name '*.txt' -exec cat {} + | wc -l | tr -d ' ' > ./txt_count.txt
```

### 3. Build the gzipped tar with ONLY the `.txt` files
GNU tar (default on MakuluLinux/Debian) supports a null-delimited file list:
```bash
find ./notes -type f -name '*.txt' -print0 \
  | tar -czf ./notes_backup.tar.gz --null -T -
```
Or, if you prefer an explicit list:
```bash
find ./notes -type f -name '*.txt' > /tmp/txtlist.txt
tar -czf ./notes_backup.tar.gz --null -T /tmp/txtlist.txt
```
Because the list is built with `-name '*.txt'`, `.log` files are **never** included — no `--exclude` needed.

### 4. Verify both outputs
```bash
cat ./txt_count.txt                       # must be a bare integer, e.g. 2
tar -tzvf ./notes_backup.tar.gz           # list members; confirm no .log entries
tar -tzf ./notes_backup.tar.gz | grep -c '\.log$'   # must print 0
```

## Pitfalls & Troubleshooting

- **`wc -l` prints the filename instead of a number** — happens when only one file is passed via `xargs` without `cat`. Fix: always pipe through `cat --` or use `-exec cat {} +`.
- **Padded/whitespace number in the output file** (`      2`) — some `wc` builds pad the count. Fix: `| tr -d ' '` or `| awk '{print $1}'`.
- **Archive accidentally contains `.log` files** — caused by using `tar -czf out.tar.gz ./notes` (whole directory). Fix: never archive the directory; always feed an explicit `find -name '*.txt'` list.
- **`tar: Cannot stat: No such file or directory`** — caused by unquoted `$(find ...)` word-splitting on spaces. Fix: use `--null -T -` with `-print0`, or `tar -czf out.tgz --files-from=- --null`.
- **`tar: --null: Option not supported`** — non-GNU tar (BSD/macOS). Fallback: `find ./notes -type f -name '*.txt' | tar -czf ./notes_backup.tar.gz -T -` (safe only when no spaces in paths), or use `gtar`.
- **Paths inside the archive include `./notes/...`** — usually desired; if the grader expects bare filenames, add `-C ./notes` and pass only basenames: `find ./notes -type f -name '*.txt' -printf '%P\0' | tar -czf ./notes_backup.tar.gz -C ./notes --null -T -`.
- **Zero-byte or missing final line** — `wc -l` counts newline characters; a file whose last line lacks a trailing newline is undercounted by 1. If the task expects "logical lines", use `awk 'END{print NR}'` per file and sum: `find ./notes -name '*.txt' -exec awk 'END{n+=NR} END{print n+0}' {} +`.
- **Empty result set** — if no `.txt` files match, `xargs cat` may error; add `xargs -0 -r` (GNU) so it no-ops, and write `0` explicitly.
