---
name: network-port-monitoring
description: Provides reliable commands to identify processes listening on specific network ports by bypassing output truncation issues.
triggers: ["what is listening on port", "find PID for port", "check network port occupancy"]
---

# Network Port Monitoring

## Overview
This skill provides a reliable method for identifying which processes (PIDs) are bound to specific network ports. It addresses common issues with output truncation in system tools like `ss` by utilizing `netstat` with elevated privileges.

## Proven Procedure
To find which processes are listening on specific ports (e.g., 80, 443, 8080), execute the following command:

```bash
sudo netstat -tulpn | grep -E ':(80|443|8080)'
```

- `-t`: Show TCP ports.
- `-u`: Show UDP ports.
- `-l`: Show only listening sockets.
- `-p`: Show the PID and name of the program to which each socket belongs.
- `-n`: Show numerical addresses instead of trying to determine symbolic host, port, or user names.
- `sudo`: Required to see the PIDs of processes owned by other users or the system.

## Pitfalls & Troubleshooting
- **Permission Denied:** If you omit `sudo`, you will see the port status but the PID/Program name columns will be empty for processes you do not own. Always prepend `sudo` for full visibility.
- **Output Truncation:** If `ss` output appears truncated or fails to list all entries, prioritize `netstat` as it provides a more stable, complete stream for grep filtering in this environment.
- **Port Ranges:** To check a range of ports, modify the grep regex: `grep -E ':(80|443|808[0-9])'`.
