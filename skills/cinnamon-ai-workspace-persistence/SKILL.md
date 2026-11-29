---
name: cinnamon-ai-workspace-persistence
description: Sets up and manages reliable, persistent file-based storage for AI agent context, memory, and workspace logs.
triggers: ["setup ai memory", "create workspace file", "fix ai write permissions", "persistent context storage"]
---

# AI Workspace Persistence

## Overview
This skill handles the creation and configuration of persistent text files used to store AI conversation history, long-term memory, or task scratchpads. It ensures the AI agent has the correct ownership and permission levels to read and append to these files without encountering "Permission Denied" errors or filesystem locks.

## Proven Procedure
To establish a persistent workspace file that the AI can reliably read and write to:

1.  **Define and Create the Workspace:**
    Identify the target path (usually in the user's home directory).
    ```bash
    mkdir -p ~/workspace
    touch ~/workspace/conversation_memory.txt
    ```

2.  **Set Ownership (Crucial):**
    Ensure the user (and the AI running under the user's context) owns the file. This resolves the most common "chmod" issues.
    ```bash
    sudo chown $USER:$USER ~/workspace/conversation_memory.txt
    ```

3.  **Configure Permissions:**
    Set restrictive but functional permissions (Read/Write for owner).
    ```bash
    chmod 664 ~/workspace/conversation_memory.txt
    ```

4.  **Verification Pattern:**
    Use this command to confirm accessibility:
    ```bash
    echo "Test memory write" >> ~/workspace/conversation_memory.txt && cat ~/workspace/conversation_memory.txt
    ```

## Pitfalls & Troubleshooting
*   **Permission Denied:** If permissions persist
