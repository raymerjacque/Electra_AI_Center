---
name: cinnamon-electra-skills-sync-verify
description: Verifies that the installed Electra skills in ~/.electra/skills are in sync with the Electra_AI_Center GitHub repo, and repairs drift. Use when asked whether skills are up to date, after cloning/pulling the Electra repo, or when a skill appears missing or stale.
triggers: ["are my electra skills in sync with github", "verify ~/.electra/skills matches the repo", "refresh or reinstall electra skills from github", "a skill is missing or outdated after updating Electra"]
---

# Electra Skills Sync Verification

## Overview
The Electra skill library lives in two places:

| Location | Role |
|---|---|
| `~/.electra/skills/` | **Active** skills directory the agent actually loads |
| `~/Electra-Extensions/Electra_AI_Center/skills/` | **Source of truth** cloned from GitHub |

This skill gives a fast, deterministic procedure to (a) confirm network reachability to GitHub, (b) count and compare both trees, (c) prove they are identical, and (d) repair drift if they are not. Invoke it whenever the user asks whether installed skills match the repo, after pulling the Electra repo, or when a skill seems missing/stale.

## Proven Procedure

### 1. Confirm outbound connectivity to GitHub
```bash
curl -I https://github.com
```
Expected: `HTTP/2 200` (or `301`/`302` to the canonical host). If this fails, stop — everything below is moot and the machine is offline or behind a proxy.

```bash
# Optional: confirm DNS + TLS separately if curl -I hangs
getent hosts github.com
curl -sS -o /dev/null -w '%{http_code} %{time_total}s\n' https://github.com
```

### 2. Inventory the active skills directory
```bash
ls -A ~/.electra/skills | wc -l          # 288 on the reference system
ls -A ~/.electra/skills | head -20       # sanity check names (7zip, apt, cinnamon-ai-*, vlc, zram-swap-setup, ...)
stat -c '%y %n' ~/.electra/skills        # last-updated timestamp
```
Use `ls -A` (not plain `ls`) so hidden entries are counted too — a mismatch of exactly 1 usually means a stray dotfile.

### 3. Get / refresh the repo copy
```bash
REPO=~/Electra-Extensions/Electra_AI_Center

if [ -d "$REPO/.git" ]; then
    git -C "$REPO" fetch --prune origin
    git -C "$REPO" pull --ff-only
else
    mkdir -p ~/Electra-Extensions
    git clone --depth 1 https://github.com/<org>/Electra_AI_Center "$REPO"
fi
```

### 4. Compare the two trees (the actual verification)
```bash
ls -A "$REPO/skills" | wc -l
diff -rq ~/.electra/skills "$REPO/skills"
echo "exit=$?"
```
Interpretation:
- **No output + `exit=0`** → trees are byte-identical; installed skills are fully in sync with GitHub.
- `Only in <path>: <name>` → that skill exists on one side only (drift).
- `Files <a> and <b> differ` → same skill, different content (stale install).

### 5. Repair drift (only if step 4 reported differences)
```bash
# Make the active dir match the repo exactly (adds/updates/removes)
rsync -a --delete "$REPO/skills/" ~/.electra/skills/

# Or, non-destructive (add/update only, never delete local skills)
rsync -a "$REPO/skills/" ~/.electra/skills/
```
Then re-run step 4 to confirm `exit=0`.

### 6. Report
State plainly: entry count on both sides, the diff result, and the last-updated date. Example: *"288 skills in `~/.electra/skills`, 288 in the repo clone, `diff -rq` reports IDENTICAL — installed skills are in sync with GitHub (last updated Dec 19)."*

## Pitfalls & Troubleshooting

- **`curl -I` returns nothing / hangs** → offline or captive portal. Do not attempt the clone; report the connectivity failure first. Try `curl -I http://github.com` and check `resolvectl status` / `/etc/resolv.conf`.
- **`git clone` fails with "destination path already exists and is not an empty directory"** → the repo is already there; use the `git -C ... pull --ff-only` branch instead of re-cloning.
- **`git pull` refuses due to local changes** → `git -C "$REPO" stash` or `git -C "$REPO" checkout -- .` before pulling; never force-push over the source of truth.
- **Trailing slash matters for rsync** — `rsync -a repo/skills dest/` copies the *contents*; `rsync -a repo/skills dest` creates `dest/skills`. Get this wrong and you nest the tree.
- **`--delete` on rsync wipes locally-authored skills.** If the user has custom skills not in the repo, use the non-destructive form or back up first: `cp -a ~/.electra/skills ~/.electra/skills.bak.$(date +%F)`.
- **Count mismatch of 1** → almost always a hidden file (`.DS_Store`, `.gitkeep`, editor swap file). Re-check with `ls -A` on both sides before assuming real drift.
- **`diff -rq` is slow/noisy on huge trees** → narrow it: `diff -rq --exclude='.git' ~/.electra/skills "$REPO/skills"`, or compare only suspicious entries.
- **Shallow clone (`--depth 1`) has no history** — fine for content comparison, but `git log`/`git blame` on skill provenance will fail. Use a full clone if history is needed.
- **Helper script** `/home/raven/refresh_browser.sh` exists on this host for browser-side refreshes; it is unrelated to skill syncing and should not be used as a substitute for the steps above.
