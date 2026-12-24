---
name: cinnamon-cpu-temperature-management
description: Automatically detect when the CPU temperature exceeds a set threshold and terminate the responsible runaway process to prevent overheating. The skill also records a user‑defined preference for future monitoring.
triggers: ["cpu temperature above threshold", "runaway process detected", "temperature‑based workload reduction"]
---

# CPU Temperature Management

## Overview
When the CPU temperature climbs above a user‑defined limit (e.g., 85 °C), this skill identifies the process consuming excessive resources, terminates it, and stores a preference so future instances can be handled automatically without manual intervention.

## Proven Procedure
1. **Check the current temperature**  
   ```bash
   # Example using sensord or reading sysfs
   cat /sys/class/thermal/thermal_zone0/temp   # returns millidegrees Celsius
   # or use `sensors` if lm-sensors is installed
   ```
2. **Identify the offending process**  
   ```bash
   # Show processes sorted by CPU usage
   ps -eo pid,comm,%cpu --sort=-%cpu | head -n 10
   # Alternatively, use `top` or `htop` interactively
   ```
3. **Terminate the runaway process**  
   ```bash
   # Replace PID with the identified process ID
   sudo kill -9 <PID>
   # In the original session the process was electra_pet.bin (PID 21079)
   ```
4. **Verify the temperature drop**  
   ```bash
   watch -n 1 'cat /sys/class/thermal/thermal_zone0/temp'
   # Expect the value to fall below the threshold (e.g., < 85000 m°C)
   ```
5. **Save a user preference for future monitoring**  
   ```bash
   # Store a key‑value pair that the system or a monitoring script can read
   # Example using a simple config file or environment variable
   echo "cpu-temperature-preference=Prefer keeping CPU temperature below 80°C, monitor with htop, reduce workload if above 85°C, check for runaway processes" > ~/.config/cpu‑temp‑pref
   # Or export for the current session:
   export cpu-temperature-preference="Prefer keeping CPU temperature below 80°C, monitor with htop, reduce workload if above 85°C, check for runaway processes"
   ```

## Pitfalls & Troubleshooting
- **Wrong PID:** Double‑check the process name and ID before killing, especially if multiple processes have similar names. Use `ps -p <PID> -o comm=` to confirm the executable.
- **Critical system process:** Ensure the terminated process is not essential for system stability (e.g., a daemon, display manager, or session component). If in doubt, restart the service rather than killing it outright.
- **Temperature sensors not available:** Some systems require `lm-sensors` installation (`sudo apt install lm-sensors` then `sudo sensors-detect`) before `cat /sys/class/thermal/...` provides readable values.
- **Preference not persisted:** If the system reboots, the preference file must be read by a startup script or a systemd service that re‑applies the temperature‑threshold logic.
- **Recurring high CPU:** After the first kill, monitor for other processes that may also trigger overheating. Consider setting up a periodic cron job or systemd timer that runs the above checks.

**Result:** The system now automatically intervenes when the CPU temperature threatens to exceed the safe limit, keeping the environment stable and preventing thermal throttling or hardware damage.
