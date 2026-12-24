---
name: cinnamon-ai-coding-workflow
description: Enforces standardized file path declaration, surgical search/replace code editing, and strict syntax validation for complex codebases.
triggers: ["apply coding guidelines", "set up coding workflow", "standardize code editing", "initialize codebase guidelines"]
---

# AI Coding Workflow Skill

## Overview
This skill establishes a strict protocol for the AI when modifying complex codebases. It ensures readability, version control compatibility, and safety by enforcing surgical edits rather than full file rewrites.

## Proven Procedure
When triggered, the AI must adopt the following constraints for all future code interactions:
1. **File Declaration**: Every code block must be preceded by a comment or text line identifying the absolute or relative path to the file (e.g., `path/to/script.py`).
2. **Surgical Edits**: For files exceeding 40 lines, avoid re-pasting the whole file. Use the following block format to highlight changes:
   ```
   <<<<<<< SEARCH
   [Exact lines of existing code]
   =======
   [New replacement lines]
   >>>>>>> REPLACE
   ```
   Alternatively, use standard `diff` format (`--- a/file`, `+++ b/file`, `@@ ... @@`).
3. **Validation**: Every change must be followed by a verification step (e.g., running `pytest`, `flake8`, or a specific test case provided by the user) to ensure the code is production-ready.

## Pitfalls & Troubleshooting
- **Context Loss**: If the AI attempts to rewrite the entire file due to large changes, interrupt it and remind it to use the `SEARCH/REPLACE` blocks.
- **Environment Mismatch**: If `pytest` or similar tools fail (e.g., library errors like `hydra` compatibility issues), verify the virtual environment or package dependencies first before troubleshooting the code logic.
- **Large Context**: If the context window is too small for a full `SEARCH/REPLACE` block, use smaller, incremental patches.
