---
name: kde-intel-uhd-libva-optimization
description: Optimize Intel UHD Graphics (JasperLake) hardware acceleration by configuring the LIBVA_DRIVER_NAME environment variable to iHD.
triggers: ["intel uhd graphics", "jasperlake", "libva_driver_name", "iHD", "hardware acceleration", "graphics driver optimization"]
---

# Intel UHD Graphics VA-API Optimization (`LIBVA_DRIVER_NAME=iHD`)

## Overview
This skill optimizes hardware video acceleration for Intel UHD Graphics (such as JasperLake processors) under Linux / KDE Plasma environments by enforcing the modern Intel media driver (`iHD`) via environment variables.

## Proven Procedure
1. Set the VA-API driver globally for the system by appending it to `/etc/environment`:
   ```bash
   echo "LIBVA_DRIVER_NAME=iHD" | sudo tee -a /etc/environment
   ```
2. Alternatively, set it for the current user session in `~/.bashrc` or `~/.pam_environment`:
   ```bash
   echo "export LIBVA_DRIVER_NAME=iHD" >> ~/.bashrc
   source ~/.bashrc
   ```
3. Verify the active driver using `vainfo` (requires `vainfo` package):
   ```bash
   vainfo
   ```

## Pitfalls & Troubleshooting
- Ensure the `intel-media-va-driver` package is installed on the system (`sudo apt install intel-media-va-driver`).
- If older Gen 4-7 graphics are used, the older `i965` driver might be required instead of `iHD`.
