---
name: cinnamon-python-cli-scaffold-unittest
description: Use when scaffolding a small stdlib-only Python CLI project (dataclass models + JSON storage + argparse subcommands + unittest suite) and proving it works with py_compile/unittest/exit-code checks. Captures the verified 4-file layout, the testable `main(argv)` pattern, and the empty-JSON-file / exit-code pitfalls that otherwise get rediscovered each time.
triggers: ["create a python cli tool with tests", "python argparse subcommands add list done", "json storage load save python dataclass", "write unittest suite for python cli", "python project scaffold with py_compile validation"]
---

# Python CLI Scaffold + Verified Test Workflow

## Overview
Reusable recipe for building a small, dependency-free Python CLI application as a multi-file project:
`models.py` (dataclass) → `storage.py` (JSON persistence) → `cli.py` (argparse subcommands) → `test_tracker.py` (unittest).

Invoke this whenever the user asks for a "small Python CLI", "task/todo tracker", "JSON-backed CLI", or "scaffold a Python project with unit tests". It also encodes the verification loop (compile check → unit tests → end-to-end CLI smoke test → exit-code check) so the deliverable is proven, not just written.

No desktop prefix — this is a generic backend/coding workflow.

## Proven Procedure

### 0. Workspace + guidelines
```bash
PROJ="$HOME/workspace/project_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$PROJ" && cd "$PROJ"
python3 --version   # confirm 3.8+ for dataclasses / typing
```
Always declare the target path at the top of each code block, and use `SEARCH/REPLACE` blocks (not full rewrites) when patching files already >40 lines.

### 1. `models.py` — dataclass with explicit serialization
```python
# models.py
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List

@dataclass
class Task:
    id: int
    description: str
    done: bool = False
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(
            id=int(data["id"]),
            description=str(data["description"]),
            done=bool(data.get("done", False)),
            created_at=str(data.get("created_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))),
        )

    def mark_done(self) -> None:
        self.done = True

    def __str__(self) -> str:
        return f"[{'x' if self.done else ' '}] #{self.id}: {self.description}"
```
Key points: `from_dict` uses `.get()` with defaults so older/partial JSON never raises `KeyError`; `__str__` gives free pretty printing in the CLI.

### 2. `storage.py` — JSON load/save that survives missing AND empty files
```python
# storage.py
import json, os, tempfile
from typing import List
from models import Task

def load_tasks(path: str) -> List[Task]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        raw = fh.read().strip()          # <-- empty-file guard
    if not raw:
        return []
    data = json.loads(raw)
    if isinstance(data, dict):           # tolerate {"tasks": [...]}
        data = data.get("tasks", [])
    return [Task.from_dict(item) for item in data]

def save_tasks(path: str, tasks: List[Task]) -> None:
    parent = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(parent, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump([t.to_dict() for t in tasks], fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)            # atomic on POSIX
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def next_id(tasks: List[Task]) -> int:
    return max((t.id for t in tasks), default=0) + 1
```

### 3. `cli.py` — argparse subcommands with a testable `main(argv)`
```python
# cli.py
import argparse, sys
from models import Task
from storage import load_tasks, save_tasks, next_id

def cmd_add(args) -> int:
    tasks = load_tasks(args.file)
    task = Task(id=next_id(tasks), description=" ".join(args.description))
    tasks.append(task)
    save_tasks(args.file, tasks)
    print(f"Added {task}")
    return 0

def cmd_list(args) -> int:
    tasks = load_tasks(args.file)
    if args.done is not None:
        tasks = [t for t in tasks if t.done is args.done]
    if not tasks:
        print("No tasks.")
        return 0
    for t in tasks:
        print(t)
    return 0

def cmd_done(args) -> int:
    tasks = load_tasks(args.file)
    for t in tasks:
        if t.id == args.id:
            t.mark_done()
            save_tasks(args.file, tasks)
            print(f"Done {t}")
            return 0
    print(f"error: no task with id {args.id}", file=sys.stderr)
    return 1

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tracker", description="JSON-backed task tracker")
    p.add_argument("--file", "-f", default="tasks.json", help="path to JSON store")
    sub = p.add_subparsers(dest="command", required=True)

    pa = sub.add_parser("add", help="add a task")
    pa.add_argument("description", nargs="+")
    pa.set_defaults(func=cmd_add)

    pl = sub.add_parser("list", help="list tasks")
    pl.add_argument("--done", action="store_true", default=None)
    pl.set_defaults(func=cmd_list)

    pd = sub.add_parser("done", help="mark a task done")
    pd.add_argument("id", type=int)
    pd.set_defaults(func=cmd_done)
    return p

def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
```
**Critical design rule:** `main(argv=None)` returns an `int` and never calls `sys.exit()` itself. Only the `__main__` guard exits. This makes every command unit-testable in-process.

### 4. `test_tracker.py` — unittest, no subprocess, temp files
```python
# test_tracker.py
import json, os, tempfile, unittest
from models import Task
from storage import load_tasks, save_tasks, next_id
from cli import main

class SerializationTests(unittest.TestCase):
    def test_round_trip(self):
        t = Task(id=1, description="write tests")
        self.assertEqual(Task.from_dict(t.to_dict()), t)

    def test_from_dict_defaults(self):
        t = Task.from_dict({"id": 7, "description": "legacy"})
        self.assertFalse(t.done)
        self.assertTrue(t.created_at)

    def test_str_format(self):
        self.assertEqual(str(Task(id=3, description="x")), "[ ] #3: x")

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "tasks.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file_returns_empty(self):
        self.assertEqual(load_tasks(self.path), [])

    def test_empty_file_returns_empty(self):
        open(self.path, "w").close()
        self.assertEqual(load_tasks(self.path), [])

    def test_whitespace_file_returns_empty(self):
        open(self.path, "w").write("   \n")
        self.assertEqual(load_tasks(self.path), [])

    def test_save_then_load(self):
        save_tasks(self.path, [Task(id=1, description="a"), Task(id=2, description="b", done=True)])
        tasks = load_tasks(self.path)
        self.assertEqual([t.description for t in tasks], ["a", "b"])
        self.assertTrue(tasks[1].done)

    def test_save_creates_missing_dir(self):
        nested = os.path.join(self.tmp.name, "sub", "tasks.json")
        save_tasks(nested, [Task(id=1, description="a")])
        self.assertTrue(os.path.exists(nested))

    def test_next_id(self):
        self.assertEqual(next_id([]), 1)
        self.assertEqual(next_id([Task(id=4, description="a")]), 5)

class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "tasks.json")

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, *argv):
        return main(["--file", self.path, *argv])

    def test_add_then_list(self):
        self.assertEqual(self._run("add", "buy", "milk"), 0)
        self.assertEqual(self._run("list"), 0)
        self.assertEqual(len(load_tasks(self.path)), 1)

    def test_done_marks_task(self):
        self._run("add", "task")
        self.assertEqual(self._run("done", "1"), 0)
        self.assertTrue(load_tasks(self.path)[0].done)

    def test_done_missing_id_returns_1(self):
        self._run("add", "task")
        self.assertEqual(self._run("done", "99"), 1)

    def test_list_empty_returns_0(self):
        self.assertEqual(self._run("list"), 0)

    def test_no_command_errors(self):
        with self.assertRaises(SystemExit):
            main(["--file", self.path])

if __name__ == "__main__":
    unittest.main()
```

### 5. Verification loop (always run all four)
```bash
cd "$PROJ"
python3 -m py_compile models.py storage.py cli.py test_tracker.py && echo "COMPILE OK"
python3 -m unittest discover -v 2>&1 | tail -20
python3 -m unittest -v 2>&1 | tail -5          # explicit module run
# end-to-end smoke test
python3 cli.py --file /tmp/demo.json add write docs
python3 cli.py --file /tmp/demo.json list
python3 cli.py --file /tmp/demo.json done 1
python3 cli.py --file /tmp/demo.json done 42; echo "exit=$?"   # expect exit=1
cat /tmp/demo.json
```
Expected final line: `OK (tests run)` with 0 failures / 0 errors. Report the exact test count and the exit-code check in the summary.

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | `tasks.json` exists but is **empty** (0 bytes) — `json.load()` chokes on empty input. This is the #1 bug in this scaffold. | Read → `.strip()` → return `[]` if empty (see `load_tasks`). Add explicit tests for empty and whitespace-only files. |
| `KeyError: 'done'` / `'created_at'` | Hand-written or older JSON missing fields. | Always use `data.get(key, default)` in `from_dict`. |
| `error: the following arguments are required: command` in tests | `add_subparsers(required=True)` raises `SystemExit(2)`, not a return code. | Test it with `assertRaises(SystemExit)`, never assert an int return. |
| Tests hang or write into the repo | CLI defaults to `./tasks.json`. | Always pass `--file <tmpdir>/tasks.json`; never let tests touch the working tree. |
| `ModuleNotFoundError: No module named 'models'` | Tests run from the wrong cwd. | Run `python3 -m unittest discover` **from the project dir**, or `export PYTHONPATH="$PROJ"`. |
| Corrupted JSON after a crash mid-write | Non-atomic `open(path,"w")`. | Write to `tempfile.mkstemp` in the same dir, then `os.replace()` (atomic on POSIX). |
| `TypeError: unhashable` / shared mutable state | Mutable default like `field(default=[])`. | Use `default_factory=list`. |
| Stale bytecode masks an edit | `__pycache__` from a previous run. | `find . -name __pycache__ -exec rm -rf {} +` then re-run. |
| `dataclasses.JSONEncoder` used for output | Not needed and non-deterministic ordering. | Use plain `json.dump([t.to_dict() ...], indent=2)` — keeps the file human-editable. |
| Editing a >40-line file by rewriting it | Loses unrelated changes / violates project guidelines. | Use `<<<<<<< SEARCH / ======= / >>>>>>> REPLACE` blocks with exact surrounding context lines. |

**Scope guard:** stdlib only (`dataclasses`, `json`, `argparse`, `unittest`, `tempfile`, `os`, `datetime`). Do not add `click`, `typer`, `pytest`, or `pydantic` unless explicitly requested — if the user wants pytest, the same test bodies work with `assert` + `tmp_path` fixtures.
