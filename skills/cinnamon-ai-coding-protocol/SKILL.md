---
name: cinnamon-ai-coding-protocol
description: Standardizes the AI's coding workflow by enforcing file path declarations, surgical search/replace blocks, and mandatory test creation.
triggers: ["codeworkflow", "coding-standards", "setup-test-suite", "code-modification-policy"]
---

# AI Coding Protocol

## Overview
This skill implements a rigorous coding standard for AI-assisted development. It prevents large-scale file rewrites, mandates path declarations for context management, and ensures that every code change is validated through a verified test suite.

## Proven Procedure
1. **Context Initialization**: Always declare target file paths at the start of every code block or modification request (e.g., `path/to/script.py`).
2. **Surgical Modifications**: For files exceeding 40 lines, utilize the SEARCH/REPLACE block format to prevent context loss:
   ```
   <<<<<<< SEARCH
   [exact lines from the current file]
   =======
   [new replacement lines]
   >>>>>>> REPLACE
   ```
3. **Validation Requirements**:
   - Every new feature or fix must be accompanied by a corresponding test file (e.g., `test_main.py` for Python projects).
   - If no existing framework is detected, define a basic entry-point test that asserts successful execution or functional output.
   - Run the test suite immediately after applying changes.

## Pitfalls & Troubleshooting
- **Large Context Windows**: Avoid rewriting entire files; if the AI attempts to rewrite more than 50% of a file, force it to use a search/replace pattern.
- **Verification Failures**: If the `run_tests` phase fails, do not complete the task. Debug the failure until the exit code is 0.
- **Missing Frameworks**: If no test framework exists, creating a simple `assert` script or a `Makefile` `test` target is mandatory before concluding the development cycle.
