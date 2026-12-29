---
name: cinnamon-login-failure-repair
description: Use when a Cinnamon/MakuluLinux desktop fails to log in (LightDM auth failure, login loop, black screen after session start), especially after installing dock/WM packages such as cairo-dock-metacity that replace or conflict with cinnamon-session/metacity. Covers PAM triage with pamtester, account lockout resets, session/WM restoration, and LightDM repair.
triggers: ["login is failing after installing cairo-dock-metacity", "cinnamon login loop black screen", "lightdm authentication failure pam_unix", "pamtester authentication failure but sudo works", "repair cinnamon desktop login"]
---

# Cinnamon Login Failure Repair (LightDM / PAM / cairo-dock-metacity)

## Overview
Cinnamon sessions on MakuluLinux are started by **LightDM → cinnamon-session → metacity/muffin (WM)**. Installing
`cairo-dock-metacity` (or any dock/WM package) can (a) pull in a second window manager that hijacks the session,
(b) leave a half-configured dpkg state that breaks `cinnamon-session`, or (c) coincide with a PAM/account problem
that makes LightDM reject the password while `sudo`/`su` still work.

This skill gives a fast, ordered triage that separates the two root causes:

| Symptom | Root cause family |
|---|---|
| `pamtester lightdm <user> authenticate` fails, but `su`/`sudo` succeed | PAM stack / account policy / lockout |
| Password accepted, then black screen or bounce back to greeter | Session or window-manager breakage (cairo-dock-metacity, cinnamon-session) |
| Greeter never appears / LightDM dead | Display manager or X/Wayland layer |

**Always work from a TTY first** (`Ctrl`+`Alt`+`F2`…`F6`) or recovery-mode root shell — do not attempt repairs from
inside a session that may die.

## Proven Procedure

### 0. Get a working shell
```bash
# TTY login attempt
Ctrl+Alt+F2   # then log in with user + password

# If TTY login also fails -> boot recovery mode (root shell) or GRUB -> edit linux line,
# append:  rw init=/bin/bash   then:  mount -o remount,rw /
```

### 1. Confirm dpkg/apt is not half-broken (cairo-dock-metacity installs often are)
```bash
sudo dpkg --configure -a
sudo apt-get -f install
sudo apt-get install --reinstall cinnamon-session cinnamon-session-cinnamon cinnamon-settings-daemon \
                              cinnamon-control-center cinnamon-desktop-data muffin lightdm
ls -l /usr/share/xsessions/          # cinnamon.desktop MUST exist
cat /usr/share/xsessions/cinnamon.desktop | grep Exec
```
If `cinnamon.desktop` is missing or its `Exec=` points at a nonexistent binary, the greeter will accept the
password and immediately return to the login screen.

### 2. Isolate PAM with pamtester (the fast discriminator)
```bash
sudo apt-get install -y pamtester

for svc in lightdm login su sudo gdm-password cinnamon; do
  printf '%s -> ' "$svc"
  pamtester -v "$svc" "$USER" authenticate 2>&1 | tail -1
done
```
Interpretation:
* **`lightdm` fails, `login` + `su` succeed** → the LightDM PAM stack or greeter is the problem (step 3).
  Note: `lightdm`/`gdm-password` stacks include `pam_systemd`/`pam_gnome_keyring` and can report failure
  outside a real display session — confirm with `journalctl -u lightdm` before "fixing" PAM.
* **All services fail** → account/password/shadow problem (step 4).
* **All succeed** → the failure is *after* authentication → session/WM problem (step 6).

### 3. Inspect and restore the PAM stack
```bash
ls -l /etc/pam.d/ | egrep 'lightdm|common|login|su|sudo'
sudo diff -u /usr/share/pam-configs/* /dev/null 2>/dev/null   # sanity only
grep -v '^#' /etc/pam.d/common-auth | grep -v '^$'
grep -v '^#' /etc/pam.d/lightdm      | grep -v '^$'
grep -v '^#' /etc/pam.d/lightdm-greeter | grep -v '^$'

# verify every referenced module actually exists
awk '/^[^#]/{for(i=2;i<=NF;i++) if($i ~ /pam_.*\.so/) print $i}' \
    /etc/pam.d/common-auth /etc/pam.d/lightdm \
  | sort -u | while read m; do
      find /lib/security /lib/*/security /usr/lib*/security -name "$m" -print -quit | grep -q . \
        && echo "OK   $m" || echo "MISS $m"
    done

# rebuild the common-* stack from pam-configs (safe, reversible)
sudo pam-auth-update --force
```
Also check the classic "silent" blockers:
```bash
ls -l /etc/nologin /run/nologin /var/run/nologin 2>/dev/null && sudo rm -f /etc/nologin /run/nologin
grep -E '^(auth|account|password|session)' /etc/pam.d/lightdm | grep -i 'pam_nologin\|pam_access\|pam_time'
sudo ls -l /etc/security/access.conf && grep -v '^#' /etc/security/access.conf | grep -v '^$'
```

### 4. Account / lockout / password state
```bash
passwd -S "$USER"                 # second field: P=usable, L=locked, NP=no password
chage -l "$USER"                  # look for "Password expires" / account expiry
sudo grep "^$USER:" /etc/shadow   # must NOT start with '!' or '*'
faillock --user "$USER"           # repeated pamtester tests can LOCK the account
sudo faillock --user "$USER" --reset
sudo pam_tally2 -u "$USER" -r 2>/dev/null   # older stacks
sudo passwd "$USER"               # reset password if the hash is corrupt
```
> **Important:** every failed `pamtester` run counts against `pam_faillock`. Reset the counter *before*
> re-testing, otherwise you lock yourself out of the GUI while the CLI still works.

### 5. Resource / permission blockers that look like auth failures
```bash
df -h /  /home ; df -i / /home          # full disk or inodes => login loop
sudo ls -ld /home/$USER /home/$USER/.Xauthority
sudo rm -f /home/$USER/.Xauthority      # stale root-owned X auth file
sudo chown -R $USER:$USER /home/$USER/.cache /home/$USER/.config 2>/dev/null
sudo ls -l /tmp | head                  # /tmp must be 1777
```

### 6. Remove the cairo-dock-metacity / metacity conflict
`cairo-dock-metacity` is a Metacity-flavoured dock build; on Cinnamon it is redundant and can install a
competing WM or autostart entries that kill the session.

```bash
# see what it dragged in
dpkg -l | egrep 'cairo-dock|metacity|muffin|mutter'
apt-cache depends cairo-dock-metacity

# remove it (preferred on Cinnamon)
sudo apt-get remove --purge cairo-dock-metacity
sudo apt-get autoremove --purge

# make sure Cinnamon's own WM is intact
sudo apt-get install --reinstall muffin cinnamon-session

# kill stray metacity autostart entries
ls -l ~/.config/autostart/ /etc/xdg/autostart/ | egrep -i 'metacity|cairo-dock'
rm -f ~/.config/autostart/*metacity* ~/.config/autostart/*cairo-dock*

# reset Cinnamon WM/session settings to defaults (run as the user, not root)
dconf dump / > ~/dconf-backup.ini
dconf reset -f /org/cinnamon/
dconf reset -f /org/metacity/ 2>/dev/null
rm -f ~/.xsession-errors ~/.xsession-errors.old
```

### 7. Verify LightDM configuration
```bash
grep -vE '^\s*(#|$)' /etc/lightdm/lightdm.conf
sudo ls -l /etc/lightdm/lightdm.conf.d/
# user-session must be cinnamon (or cinnamon.desktop present in xsessions)
cat /etc/lightdm/lightdm.conf.d/*.conf 2>/dev/null

# if autologin was left pointing at a broken session:
sudo sed -i 's/^\s*autologin-user=.*/#autologin-user=/' /etc/lightdm/lightdm.conf

sudo systemctl status lightdm --no-pager
sudo journalctl -u lightdm -b --no-pager | tail -50
sudo tail -50 /var/log/lightdm/lightdm.log
sudo tail -50 /var/log/lightdm/seat0-greeter.log
```

### 8. Restart and confirm
```bash
sudo systemctl restart lightdm
# or, from a TTY, test the session manually as the user:
#   startx /usr/bin/cinnamon-session   (after installing xinit)
```
Successful login is confirmed when `loginctl session-status` shows `Type=x11`, `Desktop=cinnamon`.

```bash
loginctl list-sessions
loginctl show-session $(loginctl | awk '/'"$USER"'/ {print $1}') -p Type -p Desktop -p Active
```

## Pitfalls & Troubleshooting
* **`pamtester` false negatives** — the `lightdm`/`gdm-password` stacks call `pam_systemd` and
  `pam_gnome_keyring`, which can fail when run from a plain TTY. Never conclude "PAM is broken" from a single
  `lightdm` test; cross-check with `login` and `su`, and with `journalctl -u lightdm`.
* **Self-inflicted lockout** — repeated `pamtester` failures increment `pam_faillock`. Always run
  `sudo faillock --user $USER --reset` after testing, or you will convert a GUI problem into a total lockout.
* **`pamtester` reads the password from the TTY**, not stdin — piping `echo pass |` does not work reliably;
  use `expect` or type it at the prompt.
* **Root-owned dotfiles** — a `sudo` command run inside the user's home (e.g. `sudo dconf ...`,
  `sudo rm -rf ~/.cache`) leaves root-owned files that make cinnamon-session abort *after* successful auth.
  Fix with `sudo chown -R $USER:$USER ~`.
* **Full `/home` or full inode table** produces an authentic-looking "login fails, returns to greeter" loop.
  Check `df -h` and `df -i` before touching PAM.
* **Do not remove `lightdm` to "fix" things** — MakuluLinux Cinnamon depends on it for the greeter;
  reinstall with `sudo apt-get install --reinstall lightdm lightdm-gtk-greeter` instead.
* **Don't mix WMs** — Cinnamon uses `muffin`. Installing metacity/mutter-based packages gives you a session
  with no decorations, no keybindings, and often a dead panel. Remove them rather than trying to configure both.
* **If the greeter itself never appears**, the fault is X/graphics, not PAM: check
  `journalctl -b -p err`, `Xorg.0.log`, and whether `lightdm-gtk-greeter` is installed.
* **Last resort** — boot an older kernel/snapshot from GRUB, or restore `~/.config` and `/etc/pam.d` from the
  backup taken in step 6, then re-apply only the packages you actually need.
