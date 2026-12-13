---
name: cinnamon-telegram-system-gateway
description: Controls the MakuluLinux Cinnamon system via a custom Python Telegram bot gateway (telegram_gateway.py) for executing remote desktop actions and commands.
triggers: ["telegram bot steuerung", "computer über telegram steuern", "telegram gateway python", "cinnamon telegram remote control"]
---

# Cinnamon Telegram System Gateway

## Overview
This skill covers setting up and extending a custom Python-based Telegram bot (`telegram_gateway.py`) to remotely control system actions, applications (like VLC), and desktop states via Telegram messages on MakuluLinux Cinnamon, excluding heavy disk copy operations.

## Proven Procedure
1. Locate or create the gateway script at `/home/ich/telegram_gateway.py`.
2. Implement message handlers using the Telegram Bot API (or libraries like `python-telegram-bot` or polling via `requests`).
3. Handle GUI/desktop applications by explicitly exporting the display (`export DISPLAY=:0`) before launching apps like VLC or system utilities.
4. Run and manage the background gateway process to listen for user commands.

## Pitfalls & Troubleshooting
- **Missing Display Variable**: GUI applications launched via Telegram will fail if `DISPLAY=:0` is not exported in the execution environment.
- **Scope Limitation**: Ensure disk-heavy operations (like massive file copies) are explicitly filtered out or restricted as requested by the user.
