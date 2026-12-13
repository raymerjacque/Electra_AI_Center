---
name: cinnamon-systemd-user-service-python
description: Creates, reloads, and starts a user-level systemd service to run a Python script in a virtual environment with automatic restart.
triggers: ["systemd user service", "systemd python bot", "run python script as systemd service", "systemctl user enable now"]
---

# Systemd User Service for Python Scripts

## Overview
Use this skill when deploying a background python script or bot (like a Telegram bot inside a virtual environment) as a persistent user-level systemd service that survives logouts and restarts automatically.

## Proven Procedure
1. Ensure the user systemd directory exists:
   ```bash
   mkdir -p ~/.config/systemd/user
   ```
2. Create the service file (e.g., `~/.config/systemd/user/my-bot.service`):
   ```ini
   [Unit]
   Description=My Python Service
   After=network.target

   [Service]
   ExecStart=/path/to/venv/bin/python3 /path/to/script.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=default.target
   ```
3. Reload systemd daemon, enable, and start the service:
   ```bash
   systemctl --user daemon-reload
   systemctl --user enable --now my-bot.service
   ```
4. Check status:
   ```bash
   systemctl --user status my-bot.service
   ```

## Pitfalls & Troubleshooting
- If the service fails to start due to environment variables, ensure absolute paths are used for both the python binary in the virtual environment and the script itself.
- For user-level services to run when the user is not actively logged in (if required), enable lingering: `loginctl enable-linger $USER`.
