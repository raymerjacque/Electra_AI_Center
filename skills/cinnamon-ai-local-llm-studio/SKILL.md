---
name: cinnamon-ai-local-llm-studio
description: Installs and configures LM Studio and its headless daemon 'llmster' for local LLM operations.
triggers: ["install lm studio", "setup llmster", "local llm server installation", "run lm studio on linux"]
---

# LM Studio & Llmster Installation

## Overview
This skill automates the setup of LM Studio (GUI) and `llmster` (headless daemon) on Linux systems. LM Studio provides a graphical interface for running local LLMs, while `llmster` provides a lightweight, server-native backend that operates independently of the GUI.

## Proven Procedure

### 1. Install `llmster` (Headless Daemon)
The `llmster` daemon is the core engine, ideal for headless environments or server-side background tasks. Run this directly in the terminal:

```bash
# Download and install the llmster daemon via the official script
curl -fsSL https://lmstudio.ai/install.sh | bash

# Initialize and start the daemon
lms daemon up

# Verify installation and start the server
lms server start
```

### 2. Install LM Studio (Desktop GUI)
For the graphical user interface, the recommended approach on Linux (including MakuluLinux) is to use the official installer, typically distributed as an AppImage or via Flathub/Flatpak.

```bash
# If using Flatpak (Recommended)
flatpak install flathub ai.lmstudio.LMStudio

# Alternatively, if you have the AppImage downloaded:
chmod +x LM-Studio-*.AppImage
./LM-Studio-*.AppImage
```

## Pitfalls & Troubleshooting
*   **Permissions:** `llmster` relies on system-level background execution. If `lms daemon up` fails, ensure your user has appropriate permissions to execute background processes and that you are not running in a restricted sandbox without sufficient privileges.
*   **Hardware Acceleration:** Ensure your GPU drivers (NVIDIA/AMD) are properly installed, as LM Studio relies on `llama.cpp` backends which require CUDA or ROCm for performance.
*   **Port Conflicts:** `lms server` defaults to port `1234`. If this port is occupied by another service, use `lms server start --port <custom_port>` to bypass conflicts.
