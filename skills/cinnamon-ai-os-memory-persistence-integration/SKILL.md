---
name: cinnamon-ai-os-memory-persistence-integration
description: Architecting a persistent memory-loading bridge for custom AI applications (Canvas) to load user-specific memory files from standard OS paths.
triggers: ["ai-os-memory-persistence-integration", "setup memory bridge", "how to load ai memory", "application initialization memory loading"]
---

# AI/OS Memory Persistence Integration

## Overview
This skill outlines the architectural standard for bridging AI-application memory state with the Linux file system. It solves the issue where GUI-based AI agents (like a "Canvas" or secondary AI helper) fail to access terminal aliases or environment-specific data. Instead of relying on volatile shell aliases, applications must implement a file-based ingestion routine during initialization.

## Proven Procedure
To ensure an AI application consistently loads user memory, implement an ingestion routine in the application's startup script or `main.py` entry point.

1.  **Define Standard Path:** All memory state should reside in `~/.local/share/jarvis/` (or your specific application namespace).
2.  **Implementation Pattern:** Use the following Python logic during initialization to ingest the memory state:

```python
import os

def load_ai_memory(app_data_path="~/.local/share/jarvis/memory.db"):
    """
    Ingests persistent memory state into the application runtime.
    """
    expanded_path = os.path.expanduser(app_data_path)
    
    if not os.path.exists(expanded_path):
        print(f"Memory file not found at {expanded_path}. Initializing empty state.")
        return {}

    try:
        with open(expanded_path, 'r') as f:
            # Logic to parse memory file (JSON/YAML/TXT)
            memory_data = f.read()
            return memory_data
    except Exception as e:
        print(f"Failed to load memory: {e}")
        return None
```

3.  **Application Hook:** Ensure this function is called before the main GUI loop or the primary logic thread starts, ensuring the AI "knows" the context before user interaction begins.

## Pitfalls & Troubleshooting
*   **Permissions:** Ensure the application user has read/write access to `~/.local/share/`. If the application runs as a separate user/service, you may need to adjust directory ownership via `chown`.
*   **Format Mismatch:** If your memory file is JSON, use `json.load(f)` instead of `f.read()`. If it's a simple text file, ensure you handle line endings and whitespace properly.
*   **Race Conditions:** If multiple processes write to this file simultaneously, consider using a file lock (`fcntl` in Python) to prevent corruption.
