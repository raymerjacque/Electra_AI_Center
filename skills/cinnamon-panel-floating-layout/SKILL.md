---
name: cinnamon-panel-floating-layout
description: Configure the Cinnamon desktop panel to switch between default docked and floating layout styles.
triggers: ["change cinnamon panel to floating", "enable floating panel cinnamon", "make bottom panel float", "cinnamon panel layout customization"]
---

# Cinnamon Floating Panel Configuration

## Overview
This skill handles the configuration of the Cinnamon desktop panel layout, specifically switching the standard docked panel into a "floating" layout (where the panel is detached from the screen edges with rounded corners). This is a visual customization task specific to the Cinnamon desktop environment.

## Proven Procedure
To enable or modify the floating panel layout in Cinnamon, follow these steps:

1.  **Open Panel Settings:**
    Right-click on any empty space on the panel and select **Panel Settings**. Alternatively, launch it via terminal:
    ```bash
    cinnamon-settings panels
    ```

2.  **Access Panel Configuration:**
    Ensure you have the correct panel selected (e.g., "Bottom Panel").

3.  **Toggle Floating Layout:**
    Within the Panel Settings dialog, look for the **"Panel Layout"** section.
    *   Check or toggle the option labeled **"Floating Panel"** (or "Enable floating layout").
    *   Once enabled, additional options often appear, such as **"Panel Height"**, **"Panel Width"**, or **"Corner Radius"**, allowing you to customize the floating look.

4.  **Apply Changes:**
    The changes are usually applied immediately upon selection. No restart of the shell is required, but if the panel doesn't update, you can restart Cinnamon by pressing `Alt+F2`, typing `r`, and pressing `Enter`.

## Pitfalls & Troubleshooting
*   **Missing Option:** If the "Floating" option is not visible, ensure your Cinnamon version is up to date (Floating panels were introduced in later versions of Cinnamon).
*   **Applet Conflicts:** Some applets or third-party extensions may not render correctly when the panel is set to "Floating." If a specific applet disappears or breaks, try disabling and re-enabling it within the Applet settings (`cinnamon-settings applets`).
*   **Visibility:** If the floating panel becomes invisible or unusable, reset the panel settings via dconf if necessary, but this is rarely required for the built-in floating feature.
