---
name: cinnamon-ai-os-tigervnc-network-access
description: Configures TigerVNC server to accept external connections instead of being restricted to localhost.
triggers: ["tigervnc not connecting from network", "remote vnc access restricted", "tigervnc localhost only", "vnc -localhost configuration"]
---

# TigerVNC Network Access Configuration

## Overview
This skill resolves the issue where TigerVNC server restricts connections to the local machine (`127.0.0.1`) by default, preventing external devices (phones, other computers) from connecting. It provides the steps to kill existing sessions and restart them with network-wide listening enabled.

## Proven Procedure

1.  **Stop existing VNC sessions:**
    Identify and terminate the existing, restricted VNC server session.
    ```bash
    # Check for active sessions
    vncserver -list

    # Kill the specific session (e.g., :1)
    vncserver -kill :1
    ```

2.  **Restart with network access:**
    Start the server with the `-localhost 0` flag. The `0` argument disables the localhost-only restriction, allowing connections from any IP address.
    ```bash
    # Start VNC server allowing external connections
    vncserver -localhost 0 :1
    ```

3.  **Verify listening ports:**
    Ensure the VNC port (usually 5901 for display :1) is binding to `0.0.0.0` (all interfaces) rather than `127.0.0.1`.
    ```bash
    ss -tulnp | grep 5901
    ```
    *Successful output should show `0.0.0.0:5901` or `:::5901`.*

## Pitfalls & Troubleshooting
*   **Firewall:** Even if VNC is configured to listen on `0.0.0.0`, the system firewall (e.g., `ufw`) may still block the port. Ensure the port is allowed:
    ```bash
    sudo ufw allow 5901/tcp
    ```
*   **Security Risk:** Enabling `-localhost 0` exposes the VNC server to the network. Use a strong password with `vncpasswd` to ensure the session is secure.
*   **Configuration Files:** If running a service unit (systemd), you must edit the unit file (`/etc/systemd/system/vncserver@.service`) and add `-localhost 0` to the `ExecStart` command line arguments, then reload:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart vncserver@:1.service
    ```
