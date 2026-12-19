---
name: cinnamon-kdbx-parser-verification
description: Use when re-reviewing, validating, or regression-testing the local KDBX (KeePass/KeePassXC database) parser project in ~/workspace — covers syntax checks, .bak drift comparison, unit-test suite execution, and real-file CLI smoke tests with expected signatures and exit codes.
triggers: ["relire ce projet et vérifier à nouveau", "vérifier le parseur KDBX", "test sur keepass.kdbx", "valider test_kdbx.py", "relecture projet workspace"]
---

# KDBX Parser Project Review & Verification

## Overview
Reusable verification pipeline for the KeePass **KDBX** parser project located in
`/home/plasmak/workspace/project_*/` (files `test_kdbx.py`, `test_test_kdbx.py`).

Invoke this skill whenever the user asks to "re-read / re-verify / double-check" the
KDBX project, or after any edit to the parser. It guarantees the same 5-step gate every
time instead of re-deriving the checks: syntax → drift vs `.bak` → unit tests → real-file
CLI smoke test → error-path CLI test.

## Proven Procedure

### 0. Locate the project
```bash
ls -d /home/plasmak/workspace/project_*
cd /home/plasmak/workspace/project_20261218_131851
ls -la *.py *.bak
```

### 1. Full re-read (mandatory before any edit)
Read **both** files end-to-end. Verify these invariants by hand:
- Header signature constant: `0x9AA2D903` (KeePass header signature, little-endian on disk)
- Second/file signature constant: `0x05FFA6F0` (KDBX file signature)
- Version parsing matches the KDBX spec: `Major.Minor` read as two `uint16` LE fields
  (KDBX 4.x ⇒ `4 >= major`, minor encodes sub-version, e.g. `4.1` → `0x0001 0001`)
- Header hash / `SHA256` of the protected stream is computed over the correct byte range

### 2. Syntax validation
```bash
python3 -m py_compile test_kdbx.py test_test_kdbx.py && echo "SYNTAX OK"
```

### 3. Drift check against backups
```bash
for f in test_kdbx.py test_test_kdbx.py; do
  [ -f "$f.bak" ] && { diff -u "$f.bak" "$f" && echo "$f: identical to .bak"; }
done
```
Any diff output = unintended drift → restore or re-apply intentionally.

### 4. Unit test suite
```bash
python3 -m pytest -q test_test_kdbx.py
```
Expected baseline: **10 passed**. Fewer than 10 collected ⇒ test file was truncated or a
`test_*` function was renamed (pytest only collects `test_*`).

### 5. Real-file CLI smoke test
```bash
python3 test_kdbx.py /home/plasmak/Documents/keepass.kdbx; echo "exit=$?"
```
Expected on a KeePassXC 2.7.10 locked database:
- signature validated
- `KDBX 4.1` detected
- `exit=0`

### 6. Error-path test
```bash
python3 test_kdbx.py /nonexistent/nope.kdbx; echo "exit=$?"
```
Expected: clean error message (no traceback), `exit=1`.

### 7. Reporting
Report the 5 gates explicitly (read / syntax / drift / unit / CLI) and state whether any
fix was applied. If nothing changed, say so — do **not** touch the files.

## Pitfalls & Troubleshooting
- **Never rewrite whole files for a localized change.** Use `<<<<<<< SEARCH / ======= / >>>>>>> REPLACE`
  blocks or unified diffs; the project is >40 lines per file and full rewrites destroy the
  `.bak` comparison baseline.
- **Signature byte order:** the constants are stored little-endian in the file. Comparing
  `struct.unpack("<I", ...)` against `0x9AA2D903` is correct; using `">I"` yields
  `0x03D9A299` and a false "invalid signature".
- **KDBX 4.x vs 3.1:** 4.x uses Argon2id by default (KeePassXC 2.7.x). A parser that only
  handles AES-KDF/AES 256 will still *detect* the format correctly — do not report a bug
  just because the KDF is Argon2id.
- **pytest collection:** `test_test_kdbx.py` is the *test* module, `test_kdbx.py` is the
  *parser/CLI* module despite the `test_` prefix. Running bare `pytest` in the directory can
  double-import; always target the test module explicitly.
- **Exit codes are part of the contract:** `0` = parsed OK, `1` = clean error. A traceback
  with `exit=1` is a regression, not a pass.
- **Do not modify the real database.** `/home/plasmak/Documents/keepass.kdbx` is read-only
  input; never open it in write mode during verification.
- If `.bak` files are missing, regenerate them (`cp file file.bak`) only *after* the suite
  passes, so the baseline reflects verified-good code.
