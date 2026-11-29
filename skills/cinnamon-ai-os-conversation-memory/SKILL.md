---
name: cinnamon-ai-os-conversation-memory
description: Initializes and maintains a persistent conversation history file to provide long-term memory across sessions.
triggers: ["set up conversation memory", "enable persistent chat history", "initialize memory file", "save conversation log"]
---

# AI Conversation Long-term Memory Setup

## Overview
This skill establishes a persistent storage mechanism for conversation history. By logging exchanges to a dedicated local text file (`conversation_memory.txt`), the AI can maintain context across different sessions and restarts.

## Proven Procedure
1. **Initialize the Storage File**:
   Ensure the directory exists and create the memory file.
   ```bash
   mkdir -p /home/horvath/workspace
   touch /home/horvath/workspace/conversation_memory.txt
   ```

2. **Define Log Format**:
   Standardize entries to ensure readability by the AI during initialization. Every new turn should be appended to the end of the file using the following structure:
   ```text
   [YYYY-MM-DD HH:MM:SS] User: [Content]
   [YYYY-MM-DD HH:MM:SS] AI: [Content]
   ```

3. **Initialization Protocol**:
   On system startup or task initialization, the AI must:
   - Read the existing `/home/horvath/workspace/conversation_memory.txt`.
   - Parse the history to reconstruct context.
   - Append new interactions to the file immediately upon completion.

## Pitfalls & Troubleshooting
* **File Permissions**: Ensure the AI user has read/write permissions for `/home/horvath/workspace/`. Use `chmod 644 /home/horvath/workspace/conversation_memory.txt` if necessary.
* **Large Files**: If the file grows excessively large, consider implementing a rotation or summarization script to prevent excessive token usage or slow reading times during startup.
* **Format Consistency**: Always strictly adhere to the `[YYYY-MM-DD HH:MM:SS]` timestamp format to allow for easy chronological sorting or future time-based filtering.
