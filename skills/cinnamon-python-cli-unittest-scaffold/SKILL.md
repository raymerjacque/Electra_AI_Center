---
name: cinnamon-python-cli-unittest-scaffold
description: Use when asked to scaffold a small Python CLI project (dataclass models + JSON storage + argparse subcommands) with a matching unittest suite, or when implementing money/percentage math with Decimal and validating everything with py_compile + unittest discovery.
triggers: ["create a python CLI with argparse and unit tests", "scaffold models.py storage.py cli.py test_*.py", "python unittest discovery for a new project", "decimal rounding money discount python", "run python tests and make sure they pass"]
---

# Python CLI + Unittest Scaffold (dataclass / JSON storage / argparse / Decimal)

## Overview
Reusable recipe for building a small, production-ready Python CLI package split into
`models.py` (dataclasses), `storage.py` (JSON load/save), `cli.py` (argparse subcommands),
and `test_*.py` (unittest), then validating it end-to-end. Also covers the Decimal money
pattern (`ROUND_HALF_UP`, 2-dp quantize, clamping) that avoids float drift, and the
test-expectation math that most often causes a false "failing test".

Invoke this whenever the user asks for a multi-file Python CLI with tests, or for
currency/percentage calculations that must be exact.

## Proven Procedure

### 1. Layout (declare paths at the top of every code block)
```
project/
├── models.py          # @dataclass Task
├── storage.py         # load_tasks() / save_tasks() JSON, atomic write
├── cli.py             # argparse subcommands: add / list / done
├── pricing.py         # Decimal money helpers (optional)
├── test_tracker.py    # unittest for models/storage/cli
└── test_pricing.py    # unittest for pricing
```

### 2. models.py — dataclass with round-trip serialization
```python
from dataclasses import dataclass, field, asdict
from datetime import datetime

@dataclass
class Task:
    title: str
    done: bool = False
    created: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in known})
```
Filtering unknown keys in `from_dict` keeps old JSON files loadable after schema changes.

### 3. storage.py — atomic JSON load/save
```python
import json, os, tempfile
from models import Task

def load_tasks(path: str) -> list[Task]:
    if not os.path.exists(path):
        return []                      # first run: empty list, never raise
    with open(path, "r", encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError:
            return []                  # corrupt file -> start clean, don't crash
    return [Task.from_dict(d) for d in data]

def save_tasks(tasks: list[Task], path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)) or ".", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump([t.to_dict() for t in tasks], fh, indent=2, ensure_ascii=False)
    os.replace(tmp, path)              # atomic on POSIX
```

### 4. cli.py — argparse subcommands
```python
import argparse, sys
from models import Task
from storage import load_tasks, save_tasks

def cmd_add(args):
    tasks = load_tasks(args.file)
    tasks.append(Task(title=args.title))
    save_tasks(tasks, args.file)
    print(f"Added: {args.title}")

def cmd_list(args):
    tasks = load_tasks(args.file)
    if not tasks:
        print("No tasks."); return
    for i, t in enumerate(tasks, 1):
        print(f"{i:>3}. [{'x' if t.done else ' '}] {t.title}")

def cmd_done(args):
    tasks = load_tasks(args.file)
    if not (1 <= args.index <= len(tasks)):
        sys.exit(f"Invalid task index: {args.index}")
    tasks[args.index - 1].done = True
    save_tasks(tasks, args.file)
    print(f"Done: {tasks[args.index - 1].title}")

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tracker", description="Tiny JSON task tracker")
    p.add_argument("--file", default="tasks.json")
    sub = p.add_subparsers(dest="command", required=True)   # required=True -> clear error
    a = sub.add_parser("add");  a.add_argument("title", nargs="+"); a.set_defaults(func=cmd_add)
    l = sub.add_parser("list"); l.set_defaults(func=cmd_list)
    d = sub.add_parser("done"); d.add_argument("index", type=int);  d.set_defaults(func=cmd_done)
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)

if __name__ == "__main__":
    main()
```
Use `nargs="+"` + `" ".join(args.title)` for multi-word titles, and `set_defaults(func=...)`
so `main(argv)` is directly callable from tests (no subprocess needed).

### 5. pricing.py — exact Decimal money math
```python
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

TWO = Decimal("0.01")

def _dec(value) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("bool is not a valid amount")
    if isinstance(value, float):
        value = repr(value)            # avoids 0.1 -> 0.1000000000000000055511151231257827
    try:
        return Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"not a number: {value!r}") from exc

def calculate_discount(price, percent) -> Decimal:
    p = _dec(price); pct = _dec(percent)
    if p < 0:
        raise ValueError("price must be >= 0")
    if pct < 0:
        raise ValueError("percent must be >= 0")
    if pct > 100:
        return Decimal("0.00")         # clamp: >100% off => free, never negative
    return (p * (Decimal("1") - pct / Decimal("100"))).quantize(TWO, rounding=ROUND_HALF_UP)
```

### 6. Tests — one file per module, `unittest`
```python
import unittest
from pricing import calculate_discount

class TestCalculateDiscount(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calculate_discount("100.00", "10"), Decimal("90.00"))
    def test_two_decimals(self):
        self.assertEqual(calculate_discount("19.99", "15"), Decimal("16.99"))
    def test_half_up(self):
        self.assertEqual(calculate_discount("1.005", "0"), Decimal("1.01"))
    def test_float_drift(self):
        self.assertEqual(calculate_discount(0.1, 0), Decimal("0.10"))
    def test_negative_price(self):
        with self.assertRaises(ValueError): calculate_discount(-1, 10)
    def test_negative_percent(self):
        with self.assertRaises(ValueError): calculate_discount("10", -1)
    def test_zero_percent(self):
        self.assertEqual(calculate_discount("50", 0), Decimal("50.00"))
    def test_hundred_percent(self):
        self.assertEqual(calculate_discount("50", 100), Decimal("0.00"))
    def test_over_hundred_clamps(self):
        self.assertEqual(calculate_discount("50", 150), Decimal("0.00"))
```
For the CLI, drive `main([...])` with `contextlib.redirect_stdout(io.StringIO())` and a
`tempfile.TemporaryDirectory()` for the JSON file — no subprocess, no network, fast.

### 7. Validation sequence (always run all three)
```bash
cd /home/<user>/workspace/<project>
python3 -m py_compile models.py storage.py cli.py pricing.py test_tracker.py test_pricing.py && echo "SYNTAX OK"
python3 -m unittest discover -s . -p "test_*.py" -v
python3 cli.py --file /tmp/t.json add buy milk && python3 cli.py --file /tmp/t.json list
```
Report the exact pass count (e.g. "31 tests OK: 16 pricing + 15 tracker").

## Pitfalls & Troubleshooting
- **False failing test from bad expectation math.** `33.33` at `33.33%` off = `22.221111` →
  `22.22`, **not** `22.21`. Before "fixing" the implementation, recompute the expected value
  by hand (`Decimal("33.33") * (1 - Decimal("33.33")/100)`). In this session the code was
  correct and the test expectation was wrong.
- **`ROUND_HALF_EVEN` (Python's default) gives 22.22/16.98-style surprises.** Always pass
  `rounding=ROUND_HALF_UP` explicitly for money.
- **Float inputs leak binary drift.** `Decimal(0.1)` → `0.1000000000000000055511151231257827`.
  Convert floats via `repr(value)` or, better, require `str`/`Decimal`/`int` inputs.
- **`quantize` must be the last operation**, and the result must stay a `Decimal` — never
  `float(...)` it, or the 2-dp guarantee is lost.
- **`argparse` subparsers are optional by default** (Python <3.7 silently no-ops). Pass
  `required=True` (or `dest` + manual check) so a bare invocation errors clearly.
- **`unittest discover` needs `-p "test_*.py"`** or it only finds `test*.py`-matching files
  and silently reports 0 tests. Use `-s .` when tests live at the project root.
- **Import errors under discovery:** keep modules flat in one directory and run from that
  directory; `from models import Task` fails if you run `python3 -m unittest tests.test_x`
  from the parent.
- **First-run crash:** `load_tasks` must return `[]` when the JSON file does not exist, and
  must not raise on an empty/corrupt file.
- **Non-atomic writes** truncate the JSON on crash — always write to a temp file in the same
  directory and `os.replace()`.
- **`py_compile` catches syntax only**, not runtime errors — always follow with the unittest
  run and one real CLI smoke invocation before declaring success.
