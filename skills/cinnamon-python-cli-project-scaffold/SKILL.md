---
name: cinnamon-python-cli-project-scaffold
description: Use when asked to scaffold a small multi-file Python CLI project (dataclass models, JSON persistence, argparse subcommands, unittest suite) and verify it end-to-end. Provides the proven file layout, the empty-JSON-file guard, and the exact compile/test/smoke-run commands.
triggers: ["create a python cli app with models storage and tests", "python argparse subcommand tracker", "scaffold python project with unittest and run tests", "json load save python cli tool"]
---

# Python CLI Project Scaffold (models / storage / cli / tests)

## Overview
Invoke this when a request asks for a small, self-contained Python CLI tool split into
several modules (data model, persistence layer, argparse entry point) plus a unit-test
file, with the requirement that tests actually pass.

It encodes a layout that has been verified to work on this host (Python 3, stdlib only,
no venv/pip needed), the one real bug that recurs in JSON persistence layers (empty file
→ `JSONDecodeError`), and the exact verification sequence so the task finishes in one pass
instead of iterating.

Standard layout (create under `~/workspace/project_<YYYYMMDD_HHMMSS>/` unless the user
specifies a path):

```
project_xxx/
├── models.py        # @dataclass Task + to_dict/from_dict/mark_done
├── storage.py       # load_tasks / save_tasks / next_id (JSON file)
├── cli.py           # argparse subcommands: add / list / done, --file option
└── test_tracker.py  # unittest: model, storage, CLI (patch sys.argv)
```

## Proven Procedure

### 1. Create the workspace
```bash
PROJ="$HOME/workspace/project_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$PROJ" && cd "$PROJ"
```

### 2. `models.py` — dataclass with dict round-trip
```python
from dataclasses import dataclass, field, asdict
from datetime import datetime

@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    created: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def mark_done(self) -> None:
        self.done = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(**data)
```
`from_dict` must tolerate extra/missing keys in real-world files — filter if needed:
`cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})`.

### 3. `storage.py` — JSON persistence **with the empty-file guard**
```python
import json, os
from models import Task

def load_tasks(path: str) -> list[Task]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        content = fh.read().strip()          # <-- guard: never json.loads("")
    if not content:
        return []
    return [Task.from_dict(item) for item in json.loads(content)]

def save_tasks(path: str, tasks: list[Task]) -> None:
    tmp = path + ".tmp"                       # atomic-ish write
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump([t.to_dict() for t in tasks], fh, indent=2)
    os.replace(tmp, path)

def next_id(tasks: list[Task]) -> int:
    return max((t.id for t in tasks), default=0) + 1
```

### 4. `cli.py` — argparse subcommands
```python
import argparse, sys
from models import Task
from storage import load_tasks, save_tasks, next_id

def cmd_add(args):
    tasks = load_tasks(args.file)
    tasks.append(Task(id=next_id(tasks), title=args.title))
    save_tasks(args.file, tasks)
    print(f"Added task #{tasks[-1].id}: {args.title}")

def cmd_list(args):
    tasks = load_tasks(args.file)
    if not tasks:
        print("No tasks."); return
    for t in tasks:
        print(f"[{'x' if t.done else ' '}] {t.id}: {t.title}")

def cmd_done(args):
    tasks = load_tasks(args.file)
    for t in tasks:
        if t.id == args.id:
            t.mark_done()
            save_tasks(args.file, tasks)
            print(f"Completed task #{t.id}")
            return
    sys.exit(f"Task #{args.id} not found")

def build_parser():
    p = argparse.ArgumentParser(prog="tracker", description="Simple task tracker")
    p.add_argument("--file", default="tasks.json")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add");  a.add_argument("title"); a.set_defaults(func=cmd_add)
    l = sub.add_parser("list"); l.set_defaults(func=cmd_list)
    d = sub.add_parser("done"); d.add_argument("id", type=int); d.set_defaults(func=cmd_done)
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)

if __name__ == "__main__":
    main()
```
Key points: `required=True` on `add_subparsers` (otherwise bare `python cli.py` silently
exits 0), `set_defaults(func=...)` to dispatch, and `main(argv=None)` so tests can inject
arguments without touching `sys.argv`.

### 5. `test_tracker.py` — unittest, no pytest dependency
```python
import json, os, tempfile, unittest
from models import Task
from storage import load_tasks, save_tasks, next_id
import cli

class ModelTests(unittest.TestCase):
    def test_roundtrip(self):
        t = Task(id=1, title="write docs")
        self.assertEqual(Task.from_dict(t.to_dict()), t)
    def test_mark_done(self):
        t = Task(id=1, title="x"); t.mark_done(); self.assertTrue(t.done)

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close(); self.path = self.tmp.name
    def tearDown(self):
        os.unlink(self.path)
    def test_missing_file_returns_empty(self):
        self.assertEqual(load_tasks(self.path + "_nope"), [])
    def test_empty_file_returns_empty(self):
        open(self.path, "w").close()
        self.assertEqual(load_tasks(self.path), [])
    def test_save_load_roundtrip(self):
        save_tasks(self.path, [Task(id=1, title="a"), Task(id=2, title="b")])
        self.assertEqual([t.title for t in load_tasks(self.path)], ["a", "b"])
    def test_next_id(self):
        self.assertEqual(next_id([]), 1)
        self.assertEqual(next_id([Task(id=3, title="a")]), 4)

class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close(); self.path = self.tmp.name
    def tearDown(self):
        os.unlink(self.path)
    def test_add_then_list(self):
        cli.main(["--file", self.path, "add", "buy milk"])
        self.assertEqual(len(json.load(open(self.path))), 1)
    def test_done_marks_task(self):
        cli.main(["--file", self.path, "add", "task"])
        cli.main(["--file", self.path, "done", "1"])
        self.assertTrue(load_tasks(self.path)[0].done)
    def test_done_unknown_id_exits(self):
        with self.assertRaises(SystemExit):
            cli.main(["--file", self.path, "done", "99"])

if __name__ == "__main__":
    unittest.main()
```

### 6. Verification sequence (always run all three)
```bash
cd "$PROJ"
python3 -m py_compile models.py storage.py cli.py test_tracker.py   # syntax gate
python3 -m unittest discover -s . -p "test_*.py" -v                  # unit tests
# end-to-end smoke run in a throwaway data file
python3 cli.py --file /tmp/smoke.json add "first task"
python3 cli.py --file /tmp/smoke.json add "second task"
python3 cli.py --file /tmp/smoke.json done 1
python3 cli.py --file /tmp/smoke.json list
cat /tmp/smoke.json && rm -f /tmp/smoke.json
```
Expected: `Ran N tests ... OK`, and `list` shows `[x] 1: first task` / `[ ] 2: second task`.

## Pitfalls & Troubleshooting
- **`json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`** — the classic
  failure: the JSON file exists but is empty (0 bytes, e.g. created by `touch` or a previous
  crashed run). `json.load()` on `""` raises. Fix by reading the text, `.strip()`-ing it, and
  returning `[]` when empty. Never rely on `FileNotFoundError` handling alone.
- **`ModuleNotFoundError: No module named 'models'`** — tests must run from the project root
  (`cd "$PROJ"` first) or with `PYTHONPATH="$PROJ"`. Do not use relative imports inside a
  flat package-less directory.
- **`argparse` silently does nothing** — caused by a missing `required=True` on
  `add_subparsers(dest="command")`; the parser exits 0 with no output.
- **`AttributeError: 'Namespace' object has no attribute 'func'`** — a subparser was added
  without `set_defaults(func=...)`.
- **`TypeError: __init__() got an unexpected keyword argument`** in `from_dict` — the stored
  JSON has keys the dataclass doesn't declare (schema drift). Filter keys against
  `cls.__dataclass_fields__`.
- **Tests pollute the real data file** — always pass `--file` pointing at a
  `tempfile.NamedTemporaryFile(delete=False)` path and unlink it in `tearDown`.
- **`dataclass` equality** works out of the box (field-by-field compare), so
  `assertEqual(Task.from_dict(t.to_dict()), t)` is safe — but only if `created` is stable;
  compare `to_dict()` fields individually if timestamps are regenerated.
- **Don't reach for pytest** — `python3 -m unittest discover -s . -p "test_*.py" -v` is
  stdlib-only and always available; pytest may not be installed.
- **Stale bytecode** after edits: `find . -name __pycache__ -exec rm -rf {} +` if a test
  appears to run old code.
