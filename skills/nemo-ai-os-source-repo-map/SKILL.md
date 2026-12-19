---
name: nemo-ai-os-source-repo-map
description: Use when the user asks "what is this?", "what repo am I in?", or needs to locate/modify a component inside the AI-OS Desktop (MakuluLinux) source workspace or its git worktrees. Provides the component map, orientation commands, and Debian packaging layout so future repo questions are answered instantly.
triggers: ["what is this repo", "what is this workspace", "explain the ai-os source tree", "where is the cinnamon/nemo/muffin source", "AI-OS-Desktop worktree", "which component builds this package"]
---

# AI-OS Desktop Source Repository Map

## Overview
The AI-OS workspace is **not** a single project — it is a multi-component source tree (often checked out as a git worktree such as `AI-OS-Desktop_task_<hash>` on branch `main`) that builds the MakuluLinux **AI-OS Desktop**, a fork of the **Cinnamon** desktop stack (Linux Mint upstream).

Invoke this skill when the user asks what the workspace is, which directory owns a feature, or before editing any component so the correct sub-project and Debian packaging metadata are touched.

## Proven Procedure

### 1. Fast orientation (single shot)
```bash
pwd
git rev-parse --abbrev-ref HEAD 2>/dev/null; git worktree list 2>/dev/null
ls -1
sed -n '1,60p' README.md          # project overview + latest build number (e.g. 1.0.0.135)
sed -n '1,80p' install.sh         # installer: pulls prebuilt .deb from SourceForge mirror
```

### 2. Component map (top-level directories)
| Directory | Purpose |
|---|---|
| `ai-os/` | Core desktop shell — forked **Cinnamon** (panel, menu, settings, applets, themes, calendar server) |
| `ai-os-desktop/` | Desktop packaging / meta package |
| `ai-os-session/` | Session management (cinnamon-session fork) |
| `ai-os-settings-daemon/` | Settings daemon |
| `ai-os-control-center/` | Settings / control center |
| `ai-os-software-center/` | AI-OS-branded software manager (APT / Flatpak / Snap) |
| `ai-os-backup-manager/` | AI Backup & Restore tool |
| `ai-os-terminal/` | Terminal application |
| `cjs/` | Cinnamon JavaScript runtime (GJS-based) |
| `muffin/` | Window manager (Mutter fork used by Cinnamon) |
| `nemo/` | Nemo file manager |
| `gtk4-layer-shell/` | Wayland layer-shell library |

### 3. Locate a feature / symbol across components
```bash
# Which component owns a string or symbol?
grep -rIl --exclude-dir=.git "PANEL_FAVORITES" . | cut -d/ -f2 | sort -u

# All Debian-packaged components (each has debian/control)
find . -maxdepth 3 -name control -path '*/debian/*' | sort

# Package name + version + maintainer for a component
grep -E '^(Package|Version|Maintainer|Build-Depends)' ai-os/debian/control
```

### 4. Build / packaging conventions
- Every component is an independent **Debian source package** (`debian/` dir, debhelper or meson/cmake autotools).
- Build one component:
  ```bash
  cd <component>
  dpkg-buildpackage -us -uc -b        # or: debuild -us -uc -b
  ```
- Install a locally built package:
  ```bash
  sudo apt install ../<pkg>_<ver>_<arch>.deb
  ```
- `install.sh` at the repo root does **not** build — it downloads prebuilt `.deb`s from the MakuluLinux SourceForge mirror.

### 5. Editing rules for this tree (matches the Coder Guidelines)
- Always declare the target path at the top of a code block, e.g. `ai-os/files/usr/share/cinnamon/js/ui/panel.js`.
- For files **> 40 lines**, use surgical `SEARCH/REPLACE` blocks or unified diffs (`--- a/path` / `+++ b/path` / `@@ ... @@`); never rewrite a whole large file for a localized function change.
- Validate before finishing:
  ```bash
  # JS (cjs / cinnamon applets / nemo extensions)
  gjs -c "imports.misc.util; " >/dev/null 2>&1; node --check file.js 2>/dev/null || true
  # Python (nemo scripts, software-center)
  python3 -m py_compile path/to/file.py
  # C (muffin, cjs)
  gcc -fsyntax-only $(pkg-config --cflags muffin) path/to/file.c
  ```

## Pitfalls & Troubleshooting
- **`git status` fails / "not a git repository"** → you are in a linked worktree or a plain export; use `git worktree list` from the main checkout, or treat the tree as read-only source.
- **Don't confuse `ai-os/` with `ai-os-desktop/`** — `ai-os/` is the actual Cinnamon fork source; `ai-os-desktop/` is only packaging/meta.
- **Upstream forks (`cjs`, `muffin`, `nemo`, `ai-os/`)**: changes must stay minimal and rebasable; avoid reformatting or reordering upstream files, or future Cinnamon/Mutter merges will conflict.
- **Version numbers** live in `debian/changelog` and `README.md`, not in a single config file — bump both when producing a build.
- **Editing installed system files instead of source**: files under `/usr/share/cinnamon/...` are shipped by the `.deb`; patch the source tree and rebuild, otherwise the next package upgrade wipes the change.
- **`install.sh` overwrites local builds** with SourceForge prebuilt packages — run it only for a clean baseline install.
