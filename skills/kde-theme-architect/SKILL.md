---
name: kde-theme-architect
description: An automated framework for generating and applying custom KDE Plasma theme configurations via survey-driven logic and JSON validation.
triggers: ["create kde theme", "build custom desktop environment", "configure plasma look and feel", "kde theme automation", "setup acrylic theme"]
---

# KDE Theme Architect

## Overview
This skill provides a structured approach to designing, generating, and validating custom desktop environment configurations for KDE Plasma. It utilizes a survey-driven CLI tool to collect user aesthetic preferences, generates a structured JSON configuration, and validates the output using standard testing protocols. Use this when the user requests a custom "Acrylic," "Glass," or uniquely themed KDE Plasma desktop environment.

## Proven Procedure
1. **Initiate Survey**: Use the `desktop_env_survey.md` to capture user preferences regarding transparency, blur intensity, color palettes, and panel positioning.
2. **Execute Generation**: Run the `desktop_survey_app.py` script:
   ```bash
   python3 desktop_survey_app.py --input desktop_env_survey.md --output generated_kde_theme.json
   ```
3. **Validate Config**: Execute `test_app.py` to ensure the generated `generated_kde_theme.json` complies with the required system schema:
   ```bash
   pytest test_app.py
   ```
4. **Apply Theme**: Once validated, map the JSON keys to actual KDE settings (e.g., Kvantum theme files, Plasma look-and-feel packages, or `kwriteconfig5` commands for panel/blur settings).

## Pitfalls & Troubleshooting
* **Schema Mismatch**: If `pytest` fails, ensure the `generated_kde_theme.json` contains all mandatory fields (transparency, blur_radius, accent_color).
* **Permissions**: Ensure the script has write access to `~/.local/share/plasma/` or `/usr/share/plasma/` if applying themes system-wide; it is recommended to keep custom assets in the user home directory.
* **Kvantum Dependencies**: Ensure `kvantum` is installed on the system, as most custom "Acrylic" themes rely on Kvantum for engine support.
* **Reloading**: After applying changes via script, force a Plasma shell reload:
  ```bash
  kquitapp5 plasmashell && kstart5 plasmashell
  ```
