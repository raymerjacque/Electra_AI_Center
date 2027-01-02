---
name: kde-stremio-debrid-bridge-service
description: Use when a Stremio/debrid bridge addon (e.g. deflix-stremio, TorBox/RealDebrid/AllDebrid/Premiumize proxy) lives in a project folder such as ~/apps/programma and must be run reliably as a persistent systemd service instead of a manual background process, then installed into Stremio via its manifest URL.
triggers: ["deflix-stremio service", "stremio debrid bridge addon", "run stremio addon as systemd service", "localhost:8080/manifest.json stremio", "debrid addon RealDebrid AllDebrid Premiumize setup"]
---

# Stremio Debrid Bridge as a Persistent systemd Service

## Overview
Debrid "bridge" addons (deflix-stremio and similar Node/Python Stremio addons that proxy RealDebrid / AllDebrid / Premiumize / TorBox catalogs) are usually started by hand with `node index.js &` or `python app.py &`. That dies on reboot, on terminal close, and on crash, and it silently breaks Stremio streaming.

This skill covers the verified workflow to:
1. Locate the addon project (commonly `~/apps/programma`),
2. Kill the ad-hoc background process,
3. Install it as a persistent, boot-enabled systemd service on a fixed port (default `8080`),
4. Verify `manifest.json` and `/configure` respond with HTTP 200,
5. Install the addon inside Stremio and inject the debrid API key.

Not desktop-specific — applies to Cinnamon, KDE, XFCE, GNOME, etc.

## Proven Procedure

### 1. Locate and identify the addon
```bash
cd ~/apps/programma || cd ~/apps
ls -la
# Identify the runtime + entrypoint
cat package.json 2>/dev/null | head -40      # Node: look at "main" / "scripts.start"
ls *.py app.py server.py index.js 2>/dev/null
grep -RInE "PORT|listen\(|app.run\(" --include=*.js --include=*.py . | head -20
```
Note: entrypoint file, runtime (`node` vs `python3`), and the port it binds to.

### 2. Resolve the absolute binary path (systemd does NOT use your PATH)
```bash
command -v node      # e.g. /usr/bin/node
command -v python3   # e.g. /usr/bin/python3
readlink -f "$(command -v node)"
```

### 3. Kill the old manual background process
```bash
# find it
pgrep -af "index.js|app.py|stremio|deflix" 
ss -ltnp | grep -E ':8080'          # who owns the port
# stop it gracefully
pkill -f "deflix" ; pkill -f "node .*index.js"
sleep 2; ss -ltnp | grep ':8080' || echo "port free"
```

### 4. Install dependencies once (so the service can't fail on a missing module)
```bash
cd ~/apps/programma
# Node project
[ -f package.json ] && npm install --omit=dev
# Python project
[ -f requirements.txt ] && python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
```
If a venv was created, use `~/apps/programma/.venv/bin/python` as the service executable.

### 5. Create the systemd unit
Prefer a **system** unit (survives without an active login session, easy to debug with `journalctl -u`).

```bash
sudo tee /etc/systemd/system/deflix-stremio.service >/dev/null <<'EOF'
[Unit]
Description=Deflix Stremio Debrid Bridge
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/home/YOUR_USER/apps/programma
ExecStart=/usr/bin/node /home/YOUR_USER/apps/programma/index.js
Environment=PORT=8080
EnvironmentFile=-/home/YOUR_USER/apps/programma/.env
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
```
Python variant: `ExecStart=/home/YOUR_USER/apps/programma/.venv/bin/python /home/YOUR_USER/apps/programma/app.py`

Substitute real values:
```bash
U=$(id -un); H=$(getent passwd "$U" | cut -d: -f6)
sudo sed -i "s|YOUR_USER|$U|g; s|/home/YOUR_USER|$H|g" /etc/systemd/system/deflix-stremio.service
```

### 6. Enable + start + verify
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now deflix-stremio
systemctl status deflix-stremio --no-pager
journalctl -u deflix-stremio -n 40 --no-pager

# HTTP verification — both must be 200
curl -s -o /dev/null -w "manifest:%{http_code}\n" http://localhost:8080/manifest.json
curl -s -o /dev/null -w "configure:%{http_code}\n" http://localhost:8080/configure
curl -s http://localhost:8080/manifest.json | head -c 400
```
Expected: `manifest:200`, `configure:200`, and a JSON manifest containing `id`, `name`, `version`, `resources`.

### 7. Persist the debrid API key (avoid re-typing)
```bash
cat >> ~/apps/programma/.env <<'EOF'
REALDEBRID_API_KEY=xxxxxxxx
# or ALLDEBRID_API_KEY= / PREMIUMIZE_API_KEY= / TORBOX_API_KEY=
EOF
chmod 600 ~/apps/programma/.env
sudo systemctl restart deflix-stremio
```
(`EnvironmentFile=-` with the leading dash means the service still starts if `.env` is absent.)

### 8. Install into Stremio
- Open Stremio → **Discover / Search add-on** → paste:
  `http://localhost:8080/manifest.json`
  (equivalent: `stremio://localhost:8080/manifest.json`)
- Then open **http://localhost:8080/configure** in a browser and paste the debrid API key, save.
- Re-install/refresh the addon in Stremio if catalogs don't appear immediately.

### 9. Optional: expose to other devices on the LAN
```bash
# bind on all interfaces if the addon supports it
sudo sed -i 's/^Environment=PORT=8080/Environment=PORT=8080\nEnvironment=HOST=0.0.0.0/' /etc/systemd/system/deflix-stremio.service
sudo systemctl daemon-reload && sudo systemctl restart deflix-stremio
sudo ufw allow 8080/tcp    # only if ufw is active
```
Then use `http://<LAN-IP>:8080/manifest.json` in Stremio on other devices.

## Pitfalls & Troubleshooting

| Symptom | Cause / Fix |
|---|---|
| `203/EXEC` or `status=203/EXEC` | `ExecStart` used a bare `node`/`python3`. systemd needs the **absolute** path (`/usr/bin/node`). |
| Service starts then immediately exits | Wrong `WorkingDirectory` or entrypoint. Check `journalctl -u deflix-stremio -n 50`. Set `WorkingDirectory` to the project root. |
| `EADDRINUSE :::8080` | Old manual process still holds the port: `ss -ltnp \| grep 8080` → kill it, or change `PORT`. |
| `Cannot find module ...` / `ModuleNotFoundError` | Deps not installed for that runtime/user. Run `npm install --omit=dev` or the venv pip install as the **same user** the service runs as. |
| Addon installs but no catalogs | Debrid API key not saved — open `/configure` and save, then restart the service. |
| Works in terminal, fails as service | Missing env vars. Put them in `.env` + `EnvironmentFile=`, not in your shell profile. |
| Node installed via nvm | systemd can't see nvm's PATH. Use the resolved absolute path (`~/.nvm/versions/node/vX/bin/node`) or install Node system-wide. |
| Chose a **user** unit instead | `systemctl --user enable --now` only runs while logged in. Either use a system unit, or `sudo loginctl enable-linger $USER` and place the unit in `~/.config/systemd/user/`. |
| Forgot `daemon-reload` | Unit edits silently ignored. Always `sudo systemctl daemon-reload` after editing the unit file. |
| Permission denied writing to project dir | Service `User=` differs from the folder owner: `sudo chown -R $U:$U ~/apps/programma`. |
| Stremio can't reach the addon | Stremio sandboxed/Flatpak may block localhost — verify with `curl` first; if curl works but Stremio doesn't, use the LAN IP form or grant network access to the Flatpak. |

## Quick Re-verify One-Liner
```bash
systemctl is-active deflix-stremio && systemctl is-enabled deflix-stremio && \
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8080/manifest.json
```
