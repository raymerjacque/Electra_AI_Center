---
name: cinnamon-ai-os-electra-inspection
description: Provides instructions on accessing the "Block and Inspect" security and diagnostic feature within the Electra AI Center GUI and CLI.
triggers: ["how to block and inspect", "where is block and inspect", "ai-os security inspection", "electra ai-os block process"]
---

# Electra AI-OS Block and Inspect Access

## Overview
This skill provides the pathways to access the "Block and Inspect" security feature within MakuluLinux AI-OS, which allows for isolating and analyzing suspicious agent processes.

## Proven Procedure
### GUI Access (Electra AI Canvas)
1. Launch **Electra AI Canvas**.
2. Navigate to the **"System"** or **"Security"** tab in the side panel.
3. Locate the **"Agent Control"** or **"Process Inspector"** section.
4. "Block and Inspect" options are available via the context menu (right-click) on any active agent process.

### CLI Access (Electra AI Terminal)
For direct access to the inspection module, run the following command in the terminal:
```bash
ai_terminal --inspect
```
Within this interface, you can issue `block [process_id]` to isolate a process or `inspect [process_id]` to review real-time logs and activities.

## Pitfalls & Troubleshooting
*   **Permissions:** Ensure the terminal is running with sufficient privileges if the agent process is protected. Use `sudo` if the terminal session fails to attach.
*   **Process Persistence:** If an agent immediately restarts after being blocked, check the systemd service status via `systemctl status electra-agent-*` to ensure it is not managed by an automated recovery daemon.
