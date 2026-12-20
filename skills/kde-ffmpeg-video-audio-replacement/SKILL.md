---
name: kde-ffmpeg-video-audio-replacement
description: Use when the user wants to swap, replace, mix, mute, or re-sync the audio track of a video file (e.g. "replace the audio on this video", "put music over my clip", "the sound is out of sync"). Provides verified ffmpeg/ffprobe commands for lossless video-stream copy plus audio re-encode, amix blending, and drift correction.
triggers: ["replace the audio on a video", "swap soundtrack in mp4", "add music over a video", "remove audio from video", "video audio out of sync fix", "mux audio into video with ffmpeg", "mix two audio tracks into one video"]
---

# FFmpeg Video Audio Replacement / Muxing

## Overview
Handles any operation that changes the audio track of an existing video file: full replacement, adding/mixing a second audio track, stripping audio, or fixing A/V drift. The key insight is that the **video stream can be stream-copied (`-c:v copy`)** so the operation is near-instant and lossless — only the audio is encoded. Invoke this whenever a user asks to change the sound of a video without re-rendering the picture.

## Proven Procedure

### 0. Inspect the file first (always do this)
```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,sample_rate,channels,duration \
        -of default=noprint_wrappers=1 input.mp4
```
Confirms which stream is video (`0:v:0`), which is audio (`0:a:0`), the audio codec, and whether there are multiple tracks (e.g. commentary/secondary language).

Install if missing:
```bash
ffmpeg -version || sudo apt install ffmpeg
```

### 1. Full replacement (drop old audio, keep video untouched)
```bash
ffmpeg -i video.mp4 -i newsound.mp3 \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k \
  -shortest output.mp4
```
- `-c:v copy` → video copied bit-for-bit, no re-render, no quality loss.
- `-c:a aac` → required for broad MP4/MOV compatibility.
- `-shortest` → stops at whichever input ends first (prevents a frozen last frame with music continuing).

### 2. Mix new audio *over* the original (music under dialogue)
```bash
ffmpeg -i video.mp4 -i newsound.mp3 \
  -filter_complex "[0:a]volume=1.0[bg];[1:a]volume=0.25[fx];[bg][fx]amix=inputs=2:duration=first:dropout_transition=2[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k output.mp4
```
Explicit `volume` per input is better than plain `amix`, which halves both tracks by default.

### 3. Fix audio that drifts out of sync partway through
```bash
ffmpeg -i video.mp4 -i newsound.wav \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k \
  -af aresample=async=1000:min_hard_comp=0.100:first_pts=0 \
  output.mp4
```

### 4. Offset audio by a fixed amount (sync is off by a constant)
```bash
# delay audio by 250 ms (positive = later, negative = earlier)
ffmpeg -i video.mp4 -i newsound.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -af "adelay=250|250" output.mp4

# or shift with muxing delay
ffmpeg -i video.mp4 -i newsound.wav -c:v copy -c:a aac \
  -itsoffset 0.25 -i newsound.wav -map 0:v -map 1:a output.mp4
```

### 5. Related quick ops
```bash
# Mute / strip audio entirely (instant)
ffmpeg -i video.mp4 -c:v copy -an output.mp4

# Extract audio only
ffmpeg -i video.mp4 -vn -c:a copy audio.m4a        # no re-encode
ffmpeg -i video.mp4 -vn -c:a libmp3lame -q:a 2 audio.mp3

# Trim video + new audio to a range
ffmpeg -i video.mp4 -i newsound.wav -map 0:v -map 1:a -c:v copy -c:a aac \
  -ss 00:00:10 -to 00:00:40 output.mp4

# Loop short music to match video length
ffmpeg -i video.mp4 -stream_loop -1 -i newsound.mp3 -map 0:v -map 1:a \
  -c:v copy -c:a aac -shortest output.mp4

# Streaming-friendly MP4 (moov atom at front)
ffmpeg -i video.mp4 -i newsound.mp3 -map 0:v -map 1:a -c:v copy -c:a aac \
  -shortest -movflags +faststart output.mp4
```

## Pitfalls & Troubleshooting
- **`Could not find tag for codec mp3 in stream #1`** — MP3 audio is not accepted in some MP4/MOV containers. Re-encode: `-c:a aac -b:a 192k`.
- **`Codec for stream #0:0 (video) is not supported in this container`** — e.g. copying HEVC/AV1 into `.mkv` is fine, but into `.avi` is not. Change the output container (`.mkv` or `.mp4`) rather than re-encoding.
- **Forgetting `-map`** — ffmpeg auto-picks the "best" streams and may keep the *original* audio or drop the new one. Always state `-map 0:v:0 -map 1:a:0` explicitly.
- **Frozen last frame with music playing** — you omitted `-shortest`.
- **Mixed audio sounds quiet/muffled** — `amix` averages inputs. Use explicit `volume=` filters per input (see step 2) or `amix=inputs=2:normalize=0`.
- **Drift that grows over time** — mismatched sample rates or a variable-frame-rate source. Force `-ar 48000 -af aresample=async=1000`, or for VFR phone/screen recordings add `-vsync cfr` / `-r 30` (this *does* require re-encoding video).
- **`-c:v copy` fails with "non-monotonous DTS" or corrupt output** — the source has broken timestamps; add `-fflags +genpts` or fall back to re-encoding the video (`-c:v libx264 -crf 20 -preset veryfast`).
- **Output plays but has no sound in the browser/phone** — use `-c:a aac -ac 2 -b:a 192k` and `-movflags +faststart`; 5.1/AC3 audio is not universally decodable.
- **Always write to a new filename** — never overwrite the source; if you must, use `-y` deliberately.
