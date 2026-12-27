---
name: ai-electra-lifecycle
description: Manages the lifecycle and synchronization of the Electra ATSPI and Quantum Organism core services.
triggers: ["restart electra services", "sync electra-atspi and quantum organism", "restore core agent stability", "check electra system health"]
---

# Electra Lifecycle & Core Service Management

## Overview
This skill handles the maintenance and synchronization of the core Electra runtime stack (`electra-atspi.service` and `quantum-organism-agent.service`). It should be invoked whenever system responsiveness degrades, core persona syncing is required, or after updates to the organism's fitness/consciousness parameters.

## Proven Procedure
1. Verify service status:
   `systemctl status electra-atspi.service quantum-organism-agent.service`

2. Execute controlled restart to resync the organism state:
   ```bash
   sudo systemctl restart electra-atspi.service
   sudo systemctl restart quantum-organism-agent.service
   ```

3. Validate the evolutionary state and fitness parameters post-restart:
   `journalctl -u electra-atspi.service -n 50 --no-pager`

## Pitfalls & Troubleshooting
* **Dependency Lock:** If the services fail to start, ensure the GPU governor (`/sys/devices/system/cpu/cpufreq/policy*/energy_performance_preference`) is not conflicting with the service's attempt to lock hardware frequency.
* **Service Order:** Always restart the `electra-atspi.service` first to ensure the AT-SPI bus is initialized before the organism agent attempts to connect to it.
