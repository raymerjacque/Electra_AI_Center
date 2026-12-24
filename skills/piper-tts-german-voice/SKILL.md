---
name: piper-tts-german-voice
description: Installs and configures a fully offline German text-to-speech assistant voice using Piper TTS (neural engine in /opt/piper-venv + the female de_DE-kerstin-medium voice), including the `speak-de` wrapper script. Use whenever the user asks for a German speech/voice package, a female (or male) TTS assistant voice, offline voice output, or a "speak this text" command.
triggers: ["deutsches speech paket", "deutsche assistentin / stimme installieren", "piper tts installieren", "text-to-speech deutsch offline", "speak-de", "sprachausgabe aktivieren", "voice assistant deutsch"]
---

# Piper TTS – Deutsche Assistentenstimme (offline)

## Overview
Sets up a **completely offline German TTS** stack on MakuluLinux:

| Component | Location |
|---|---|
| Piper neural engine (venv) | `/opt/piper-venv` |
| Voice models | `~/.local/share/piper-voices` |
| User wrapper command | `~/.local/bin/speak-de` |

Voice installed: **`de_DE-kerstin-medium`** (female, ~61 MB) — a natural German assistant voice.
Result: `speak-de "Hallo Welt"` speaks instantly, no network, no cloud API.

Invoke this skill when the user wants German voice output, a female/male assistant voice, or an offline TTS engine.

## Proven Procedure

### 1. Dependencies
```bash
sudo apt update
sudo apt install -y python3-venv python3-pip wget \
                    espeak-ng libespeak-ng1 espeak-ng-data \
                    alsa-utils pulseaudio-utils
```
> `espeak-ng` + its data are **mandatory** – Piper uses them for phonemization. Without them you get `RuntimeError: cannot import espeak-ng data`.

### 2. Engine into a dedicated venv
```bash
sudo python3 -m venv /opt/piper-venv
sudo /opt/piper-venv/bin/pip install --upgrade pip wheel
sudo /opt/piper-venv/bin/pip install piper-tts
sudo /opt/piper-venv/bin/pip show piper-tts | grep -i version   # note the version
```

### 3. Voice directory + German female voice (Kerstin)
```bash
mkdir -p ~/.local/share/piper-voices
cd ~/.local/share/piper-voices

BASE="https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/de/de_DE/kerstin/medium"
wget -O de_DE-kerstin-medium.onnx     "$BASE/de_DE-kerstin-medium.onnx"
wget -O de_DE-kerstin-medium.onnx.json "$BASE/de_DE-kerstin-medium.onnx.json"
```
Alternative German voices (same URL pattern, replace `kerstin`):
`thorsten` (male, high), `thorsten` (male, medium), `peter` (male, medium).
List all: `https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE`

### 4. Wrapper script `speak-de`
```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/speak-de <<'EOF'
#!/usr/bin/env bash
# speak-de - Deutsche Sprachausgabe (Piper TTS, offline)
set -euo pipefail

VENV="/opt/piper-venv"
VOICES="${PIPER_VOICES_DIR:-$HOME/.local/share/piper-voices}"
MODEL="$VOICES/de_DE-kerstin-medium.onnx"
LENGTH_SCALE="${PIPER_LENGTH_SCALE:-1.05}"   # >1 = ruhiger
SPEED="${PIPER_SPEED:-1.0}"                  # 0.8 = langsamer

play() {   # $1 = wav file
  if command -v pw-play >/dev/null 2>&1; then pw-play "$1"
  elif command -v paplay >/dev/null 2>&1; then paplay "$1"
  elif command -v aplay  >/dev/null 2>&1; then aplay -q "$1"
  else echo "Kein Audio-Backend gefunden (pw-play/paplay/aplay)." >&2; fi
}

case "${1:-}" in
  -s|--sample)
    TMP="$(mktemp --suffix=.wav)"
    "$VENV/bin/piper" --model "$MODEL" --output_file "$TMP" \
      --length-scale "$LENGTH_SCALE" --sentence-silence 0.35 \
      "Hallo, ich bin Kerstin. Deutsche Sprachausgabe ist aktiv und läuft komplett offline."
    play "$TMP"; rm -f "$TMP"; exit 0 ;;
  -f|--file)
    [ -f "${2:-}" ] || { echo "Datei nicht gefunden: ${2:-}" >&2; exit 1; }
    TMP="$(mktemp --suffix=.wav)"
    "$VENV/bin/piper" --model "$MODEL" --output_file "$TMP" \
      --length-scale "$LENGTH_SCALE" --sentence-silence 0.35 < "$2"
    play "$TMP"; rm -f "$TMP"; exit 0 ;;
  -h|--help)
    echo 'Nutzung: speak-de "Text" | speak-de -f datei.txt | speak-de -s'; exit 0 ;;
  "")
    echo 'Nutzung: speak-de "Text"'; exit 1 ;;
esac

TMP="$(mktemp --suffix=.wav)"
printf '%s' "$*" | "$VENV/bin/piper" --model "$MODEL" --output_file "$TMP" \
  --length-scale "$LENGTH_SCALE" --sentence-silence 0.35
play "$TMP"; rm -f "$TMP"
EOF
chmod +x ~/.local/bin/speak-de
```

### 5. PATH + smoke test
```bash
grep -q '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
export PATH="$HOME/.local/bin:$PATH"

speak-de -s                                  # Stimmtest
speak-de "Hallo, ich bin deine deutsche Assistentin."
speak-de -f /etc/os-release                  # Datei vorlesen
```

### 6. Optional: voices system-wide (multi-user)
```bash
sudo mkdir -p /opt/piper-voices
sudo cp ~/.local/share/piper-voices/de_DE-kerstin-medium.onnx* /opt/piper-voices/
sudo chown -R "$USER":"$USER" /opt/piper-voices
PIPER_VOICES_DIR=/opt/piper-voices speak-de -s
```

### 7. Optional: extra voices / male assistant
```bash
BASE="https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/de/de_DE/thorsten/medium"
wget -P ~/.local/share/piper-voices "$BASE/de_DE-thorsten-medium.onnx" \
                                     "$BASE/de_DE-thorsten-medium.onnx.json"
PIPER_VOICES_DIR=~/.local/share/piper-voices \
  /opt/piper-venv/bin/piper --model ~/.local/share/piper-voices/de_DE-thorsten-medium.onnx \
  -f /tmp/test.wav <<< "Test" && paplay /tmp/test.wav
```

## Pitfalls & Troubleshooting

| Symptom | Cause / Fix |
|---|---|
| `piper: command not found` | The binary lives in the venv → always call `/opt/piper-venv/bin/piper`, or `source /opt/piper-venv/bin/activate`. |
| `ModuleNotFoundError: No module named 'piper'` | venv was created without `python3-venv`; recreate it (step 2). |
| `RuntimeError` about espeak / phonemes | `sudo apt install espeak-ng libespeak-ng1 espeak-ng-data`. |
| Voice generates but **nothing is heard** | Piper only writes a WAV. Pipe/play it: `pw-play` (PipeWire) → `paplay` (PulseAudio) → `aplay` (ALSA). The wrapper auto-detects all three. Check `pactl list sinks` / correct output device. |
| `404` on the HuggingFace download | Voice path/version wrong. Use the exact pattern `.../resolve/v1.0.0/<lang>/<locale>/<voice>/<quality>/<file>` and verify the file list in the browser first. |
| Downloaded file is an HTML page, not a model | `wget` followed a redirect to a login page → re-download with `-L` and check `file de_DE-kerstin-medium.onnx` (must say *data*/*ONNX*, size ≈ 61 MB). |
| `.onnx` without `.onnx.json` | Piper refuses to load → **both** files are required, always download the `.json` too. |
| Voice sounds robotic / too fast | Tune `--length-scale` (1.0–1.3 calmer) and `--sentence-silence` (0.2–0.5); exposed as `PIPER_LENGTH_SCALE` / `PIPER_SPEED` in the wrapper. |
| `Permission denied` writing to `/opt` | Use `sudo` for the venv creation and voice copy; keep user voices in `~/.local/share/piper-voices`. |
| Command not found after reboot | `~/.local/bin` missing from PATH → add the export line to `~/.bashrc` (step 5) and re-login. |
| Umlauts (ä ö ü ß) spoken wrong | Ensure the input is UTF-8 (`locale` → `de_DE.UTF-8` or `en_US.UTF-8`); avoid piping from Latin-1 files (`iconv -f latin1 -t utf8`). |

## Quick Reference
```bash
speak-de "Text"        # direkt sprechen
speak-de -f datei.txt  # Datei vorlesen
speak-de -s            # Stimmtest
PIPER_LENGTH_SCALE=1.2 speak-de "ruhiger"
```
