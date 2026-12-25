---
name: cinnamon-webapp-desktop-shortcut
description: >
  Create a desktop shortcut (`.desktop` file) for a web application on Cinnamon when the native client (snap/flatpak) is unavailable or broken. The shortcut launches the URL in the default browser and appears in both the desktop and the application menu.
triggers: ["create-desktop-shortcut", "bluesky-desktop", "webapp-shortcut"]
---

# Create a Cinnamon Desktop Shortcut for a Web App (e.g., Bluesky)

## Overview
When a desired desktop application is only available as a web service and the snap/flatpak client fails (e.g., AppArmor D‑Bus denial), you can create a `.desktop` file that launches the URL in your default browser. The file placed on the Cinnamon desktop and in `~/.local/share/applications` will show up in the menu and on the panel, just like any native app.

## Proven Procedure
1. **Pick the URL** you want the shortcut to open (e.g., `https://bsky.app` or a specific profile link).

2. **Create the `.desktop` file** in both locations:

   ```bash
   # Desktop (appears on the Cinnamon desktop)
   cat > ~/Desktop/Bluesky_Social.desktop <<'EOF'
   [Desktop Entry]
   Version=1.0
   Type=Application
   Name=Bluesky Social
   Comment=Open Bluesky in the web browser
   Exec=firefox https://bsky.app
   Icon=firefox
   Terminal=false
   Categories=Network;WebBrowser;
   EOF

   # Application menu (shows in the Cinnamon menu)
   mkdir -p ~/.local/share/applications
   cat > ~/.local/share/applications/Bluesky_Social.desktop <<'EOF'
   [Desktop Entry]
   Version=1.0
   Type=Application
   Name=Bluesky Social
   Comment=Open Bluesky in the web browser
   Exec=firefox https://bsky.app
   Icon=firefox
   Terminal=false
   Categories=Network;WebBrowser;
   EOF
   ```

3. **Make the files executable** (required for Cinnamon to treat them as launchers):

   ```bash
   chmod +x ~/Desktop/Bluesky_Social.desktop
   chmod +x ~/.local/share/applications/Bluesky_Social.desktop
   ```

4. **Refresh the Cinnamon application menu** (if the new entry does not appear immediately):

   ```bash
   update-desktop-database ~/.local/share/applications
   ```

   *Optional*: Log out and log back in, or run `cinnamon --replace` to force a full UI reload.

5. **Launch** the app from the desktop or via the menu → *Bluesky Social*. It will open Firefox (or your configured default browser) pointing to the specified URL.

## Pitfalls & Troubleshooting
| Issue | Resolution |
|-------|------------|
| **Shortcut does not launch** | Verify the `Exec` line uses the correct browser command (`firefox`, `google-chrome`, `xdg-open`, etc.) and that the URL is correct. |
| **Permission denied / file not executable** | Run `chmod +x <file>.desktop` again. |
| **AppArmor blocks D‑Bus** (as seen with the snap client) | Using a browser‑based shortcut bypasses the D‑Bus restriction entirely; no further AppArmor tweaks needed. |
| **Icon not displayed** | Use a generic icon name (e.g., `firefox`, `browser`) or provide an absolute path to an `.png`/`.svg` file inside the `Icon=` line. |
| **Menu entry missing after reboot** | Ensure `update-desktop-database` ran; sometimes a full Cinnamon restart (`cinnamon --replace`) is required. |
| **User wants a different browser** | Replace `firefox` in the `Exec` line with the desired browser command (e.g., `google-chrome %u`). |

**When to invoke this skill:**  
- You need a quick, native‑looking launcher for any web service on a Cinnamon desktop.  
- The official snap/flatpak package is broken, unavailable, or restricted by AppArmor.  
- You prefer a single‑click icon on the desktop and in the application menu rather than opening a browser tab manually.
