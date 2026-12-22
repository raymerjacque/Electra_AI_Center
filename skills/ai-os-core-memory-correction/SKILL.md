---
name: ai-os-core-memory-correction
description: Use when the user reports that Electra keeps repeating a wrong fact about them across sessions (occupation, location, preferences) and the bad value must be purged from the persistent core memory store, replaced with a correction fact, and verified across the memory index, skills, and config.
triggers: ["you keep saying I'm a X, I'm not", "we already covered this", "why do I have to start over every time", "fix the wrong memory about me", "electra doesn't remember my correction"]
---

# Electra Core Memory Correction

## Overview
Electra persists user facts in `~/.electra/core_memory.json` plus a derived vector index, and may also echo those facts into skill notes and config files. When a fact is wrong (e.g. occupation recorded as "law enforcement coordination with Southeast Asian countries" when the user is a critical care flight paramedic), fixing only the in-chat statement does nothing — the stale value is re-injected at session start. This skill locates every occurrence of the bad fact, replaces it at the source, adds an explicit anti-recurrence correction fact, and verifies the sweep.

Invoke when the user complains that a correction "didn't stick" or that they must re-explain themselves each session.

## Proven Procedure

1. **Locate the memory store and all candidate files.**
   ```bash
   ls -la ~/.electra/
   MEM=~/.electra/core_memory.json
   grep -rIl -e "law enforcement" -e "Southeast Asia" \
     ~/.electra/ 2>/dev/null | sort -u
   ```
   Typical hits: `core_memory.json`, the vector/embedding index (e.g. `~/.electra/vector_index*` or `*.faiss`/`*.db`), `skills/*/SKILL.md`, and `config.json`.

2. **Inspect the exact record before editing** (never blind-replace JSON).
   ```bash
   jq '.' "$MEM" | grep -n -i -B4 -A4 "law enforcement"
   ```
   Note the record id/key so the replacement is surgical.

3. **Back up first.**
   ```bash
   cp -a "$MEM" "$MEM.bak.$(date +%F-%H%M%S)"
   ```

4. **Correct the fact at the source.** Replace the wrong value with the verified one, preserving schema:
   ```bash
   jq '(.facts[]? | select(.value|test("law enforcement";"i")) | .value) = "Critical care flight paramedic"' \
     "$MEM" > "$MEM.tmp" && mv "$MEM.tmp" "$MEM"
   ```
   If the store is a flat key/value or plain-text structure, edit with a targeted `sed -i` on the single matching line instead of `jq`.

5. **Add an explicit correction fact so the old claim can never resurface.** Append a durable, self-reinforcing entry:
   ```json
   {
     "type": "correction",
     "subject": "user.occupation",
     "correct_value": "Critical care flight paramedic",
     "superseded_value": "law enforcement coordination with Southeast Asian countries",
     "note": "User has NO connection to law enforcement. Stated 2x previously. Never re-assert the superseded value.",
     "corrected_at": "<ISO-8601 timestamp>"
   }
   ```
   Keep the superseded string **only** inside this correction record — that is the one acceptable place for the old phrase to remain.

6. **Rebuild / invalidate derived indexes** so the embedding layer stops serving the stale chunk:
   ```bash
   # if a rebuild CLI exists:
   command -v electra >/dev/null && electra memory reindex 2>/dev/null
   # otherwise delete the derived index so it regenerates on next start:
   rm -f ~/.electra/vector_index* ~/.electra/*.index.db
   ```

7. **Sweep skills and config for leaked copies.**
   ```bash
   grep -rIn -e "law enforcement" -e "Southeast Asia" ~/.electra/skills ~/.electra/config.json 2>/dev/null
   ```
   Fix any real occurrences; leave only the ones inside correction notes.

8. **Validate and confirm.**
   ```bash
   jq empty "$MEM" && echo "JSON OK"
   grep -rIn "law enforcement" ~/.electra/ | grep -v "superseded_value\|correction\|note"
   ```
   The final grep must return **nothing**. Then tell the user the fix is at the source and will survive restarts.

## Pitfalls & Troubleshooting
- **Fixing only the chat reply** — the #1 failure. The value lives in `core_memory.json`; it is re-injected every session, which is exactly why the user feels they "have to start over."
- **Vector index not rebuilt** — the JSON can be clean while retrieval still returns the old chunk. Always delete or reindex the derived index.
- **Blind `sed` across the whole store** — can corrupt JSON or scrub the phrase out of the correction record itself, destroying the anti-recurrence guard. Scope edits to the single record.
- **Deleting the correction note** — do not "clean up" the superseded value later; it is the only thing preventing regression.
- **Multiple memory files** — some builds split facts across `core_memory.json`, `user_profile.json`, and session caches. Grep the whole `~/.electra/` tree, not just the one file.
- **Acknowledge the repeat failure** — when the user says this was covered before, apologize briefly and confirm the permanent fix rather than re-asking for the information.
