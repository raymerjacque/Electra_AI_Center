---
name: cinnamon-systemd-user-service-setup
description: Create, configure, and manage user-level systemd background services in Linux without requiring root privileges.
triggers: ["hintergrunddienst", "systemd user service", "systemd dienst einrichten", "python bot background service"]
---

# User-Level Systemd Background Service Setup

## Overview
This skill outlines how to create, configure, and run persistent background services using user-level systemd (`systemctl --user`). This is ideal for running scripts, bots, or local daemons persistently in a user's home directory without needing root (sudo) privileges.

## Proven Procedure
1. **Create the user systemd directory:**
   ```bash
   mkdir -p ~/.config/systemd/user
   ```

2. **Create the service file:**
   Create a `.service` file inside `~/.config/systemd/user/` (e.g., `electra-telegram.service`):
   ```ini
   [Unit]
   Description=Electra Telegram Gateway Bot
   After=network.target

   [Service]
   ExecStart=/path/to/venv/bin/python3 /path/to/script.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=default.target
   ```

3. **Reload systemd and enable/start the service:**
   ```bash
   systemctl --user daemon-reload
   systemctl --user enable <service-name>
   systemctl --user start <service-name>
   ```

4. **Check status:**
   ```bash
   systemctl --user status <service-name>
   ```

## Pitfalls & Troubleshooting
- **Lingering for headless/persistent user sessions:** If the service stops when the user logs out, enable lingering for the user account:
  ```bash
  sudo loginctl enable-linger $USER
  ```
- **Environment variables:** User systemd services do not inherit the full shell environment by default. Explicitly define paths (e.g., full paths to Python virtual environments and scripts).
