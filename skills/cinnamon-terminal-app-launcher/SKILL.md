---
name: cinnamon-terminal-app-launcher
description: Use when a script/scraper must be saved as a runnable application and executed in a VISIBLE terminal window on Cinnamon, especially when gnome-terminal launches silently or the window never appears. Covers emulator detection, reliable launch invocations, lint-before-run, and screenshot verification.
triggers: ["save this as an application and run it", "open a terminal window and show the output on screen", "gnome-terminal window didn't appear", "run this scraper and display the result", "make a desktop app out of this script"]
---

# Cinnamon Terminal App Launcher & Script Packaging

## Overview
Used when the user asks to "build X and save it as an application, then run it and show me the result on screen." Two problems recur in this workflow on MakuluLinux/Cinnamon:

1. **The terminal window never appears.** `gnome-terminal` is installed but launching it from the agent's non-session context (no DBus session bus / detached parent) exits silently with code 0 and no window.
2. **The script is never validated**, so a syntax error only shows up as a blank/closing terminal window the user can't debug.

This skill gives a verified launch chain with fallbacks, a mandatory lint step, and a screenshot-based visual confirmation loop.

## Proven Procedure

### 1. Build the app in a project directory
```bash
PROJ="$HOME/workspace/project_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$PROJ"
cat > "$PROJ/kona_sales_app.sh" <<'EOF'
#!/usr/bin/env bash
# <App name> — <one-line purpose>
set -uo pipefail
...
echo "Done. Press Enter to close."
read -r
EOF
chmod +x "$PROJ/kona_sales_app.sh"
```
Always end a user-facing app with a `read -r` (or `exec bash`) pause so the window does not vanish before the user can read the number.

### 2. Lint BEFORE launching (never skip)
```bash
bash -n "$PROJ/kona_sales_app.sh" && echo "LINT_OK"
```
Fix any syntax error before touching the GUI. A broken script + silent terminal = user sees nothing.

### 3. Detect which emulators actually exist
```bash
command -v gnome-terminal x-terminal-emulator xfce4-terminal konsole st || true
```
On this host both `/usr/bin/gnome-terminal` and `/usr/bin/x-terminal-emulator` are present.

### 4. Launch with the fallback chain (this is the fix)
The complex invocation (`--wait`, `--`-heavy arg chains, `setsid` wrappers) is what caused the window not to appear. Use the **simple** form, with `x-terminal-emulator` as fallback:

```bash
APP="$PROJ/kona_sales_app.sh"

# Attempt 1 — simple gnome-terminal invocation (no --wait, no --no-fork)
gnome-terminal -- bash -c "$APP; exec bash" >/dev/null 2>&1 &

sleep 2
if ! pgrep -f "gnome-terminal" >/dev/null 2>&1; then
  # Attempt 2 — generic wrapper, most reliable from a detached/agent context
  x-terminal-emulator -e bash -c "$APP; exec bash" >/dev/null 2>&1 &
fi
```
Key rules learned:
- Do **not** pass `--wait` (it blocks and often suppresses the window when the parent is detached).
- Do **not** wrap in `setsid`/`nohup` with redirected stderr — that is what made the first launch fail silently.
- Always background the launcher (`&`) and give it ~2 s before checking with `pgrep`.
- `exec bash` at the end keeps the window open after the script finishes.

### 5. Verify visually — never assume success
```
screenshot -> /home/willis/.electra/screenshot_<timestamp>.png
analyze_image(path='/home/willis/.electra/screenshot_<timestamp>.png')
```
Confirm the window is actually on screen and the output text is legible before reporting completion to the user.

### 6. (Optional) Make it a real desktop application
```bash
cat > "$HOME/.local/share/applications/kona-sales-app.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Kona Sales Scraper
Exec=$APP
Terminal=true
Icon=applications-science
Categories=Office;Finance;
EOF
chmod +x "$HOME/.local/share/applications/kona-sales-app.desktop"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
```

## Pitfalls & Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Exit code 0, no window | `gnome-terminal` needs a session DBus bus; agent context lacks it | Fall back to `x-terminal-emulator -e bash -c '...'` |
| Window flashes and closes | Script exited immediately | Append `read -r` or `exec bash` inside the `-c` string |
| `--wait` hangs the agent | Blocking flag | Remove `--wait`; background with `&` and poll `pgrep` |
| Blank terminal, no output | Script syntax error | `bash -n` lint before launch |
| Output not visible | Window opened on another workspace/monitor | Re-screenshot and confirm; re-launch if needed |
| Scraper returns nothing | Target site has no data for the requested model year (e.g. a future MY like 2027) | App must print an explicit "no data published yet" message plus the last known total and its source/date — never print a blank or a fabricated number |

## Notes on data-scraping apps
- US new-vehicle sales are published monthly at manufacturer level; **model-level, current-model-year figures are frequently not published**, so design the app to degrade gracefully (show latest available + source + retrieval date).
- Cache the last successful result to a JSON file in the project dir so the app still displays something offline.
- Set a `curl`/`requests` timeout and a real `User-Agent`; many automotive data sites 403 on default agent strings.
