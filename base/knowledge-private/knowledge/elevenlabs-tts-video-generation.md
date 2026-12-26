---
id: elevenlabs-tts-video-generation
type: knowledge
tags: [elevenlabs, tts, ffmpeg, video, tools, media]
created: 2026-05-01
source: session-live-build
confidence: 1.0
---

# ElevenLabs TTS + ffmpeg Video Generation

Learned and validated in session 2026-05-01 — full working pipeline from text to MP4.

## ElevenLabs API

**Endpoint:** `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`  
**Auth header:** `xi-api-key: <key>`  
**Key location:** stored in the vault (fetch it at runtime, never print it)

**Working voice:** Rachel — ID `21m00Tcm4TlvDq8ikWAM`  
**Model:** `eleven_multilingual_v2` (supports EN/NL and expressive style)

### Payload (always use a file, not inline string)
```bash
cat > /tmp/tts_payload.json << 'EOF'
{
  "text": "Your text here. No special characters.",
  "model_id": "eleven_multilingual_v2",
  "voice_settings": {
    "stability": 0.45,
    "similarity_boost": 0.8,
    "style": 0.3,
    "use_speaker_boost": true
  }
}
EOF

curl -s -X POST "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM" \
  -H "xi-api-key: $(vault_get_key)" \
  -H "Content-Type: application/json" \
  -d @/tmp/tts_payload.json \
  --output output.mp3 \
  -w "%{http_code}"
```

### Critical pitfalls
- **Em-dash (—) → 400 error.** Use plain hyphen or comma instead.
- **Always write payload to file** with `cat > file`, then `-d @file`. Inline `-d '...'` breaks on special chars and backticks.
- ~25 words = ~10s audio. ~35 words = ~15s. ~90 words = ~38s at natural pace.

---

## ffmpeg Multi-Scene Video

### Architecture pattern (single-pass, all text via drawtext)
```bash
DURATION=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 audio.mp3)
FONT_BOLD="/c/Windows/Fonts/arialbd.ttf"
FONT_REG="/c/Windows/Fonts/segoeui.ttf"

ffmpeg -y \
  -f lavfi -i "color=c=0x0d1117:s=1920x1080:r=30:d=$DURATION" \
  -i audio.mp3 \
  -filter_complex "
    [0:v]
    drawbox=x=0:y=0:w=iw:h=4:color=0x58a6ff:t=fill,
    drawtext=fontfile=$FONT_BOLD:text='SLIDE 1 TEXT':fontsize=80:fontcolor=white:
      x=(w-text_w)/2:y=(h-text_h)/2:
      alpha='if(lt(t,0),0,if(lt(t,0.5),t/0.5,if(lt(t,5.5),1,if(lt(t,6),(6-t)/0.5,0))))':
      enable='between(t,0,6)',
    drawtext=fontfile=$FONT_BOLD:text='SLIDE 2 TEXT':fontsize=80:fontcolor=white:
      x=(w-text_w)/2:y=(h-text_h)/2:
      alpha='if(lt(t,6),0,if(lt(t,6.5),(t-6)/0.5,if(lt(t,11.5),1,if(lt(t,12),(12-t)/0.5,0))))':
      enable='between(t,6,12)'
    [v]
  " \
  -map "[v]" -map "1:a" \
  -t $DURATION \
  -c:v libx264 -preset medium -crf 18 \
  -c:a aac -b:a 192k \
  output.mp4
```

### Alpha fade formula
For a text element visible from S to E seconds, with 0.5s fade in/out:
```
alpha='if(lt(t,S),0,if(lt(t,S+0.5),(t-S)/0.5,if(lt(t,E-0.5),1,if(lt(t,E),(E-t)/0.5,0))))'
enable='between(t,S,E)'
```

### Color palette (dark professional)
| Use | Hex |
|-----|-----|
| Background | `0x0d1117` |
| Primary text | `white` |
| Accent blue | `0x58a6ff` |
| Accent green | `0x3fb950` |
| Accent red/warm | `0xf78166` |
| Subtitle grey | `0xaaaaaa` |

### Windows font paths (confirmed working)
- Bold: `/c/Windows/Fonts/arialbd.ttf`
- Regular: `/c/Windows/Fonts/segoeui.ttf`
- Italic: `/c/Windows/Fonts/ariali.ttf`

### Scene timing template (38s audio, 6 scenes)
| Scene | Window | Content |
|-------|--------|---------|
| 1 | 0–6s | Hook / problem statement |
| 2 | 6–11s | Product intro |
| 3 | 11–16s | Feature 1 |
| 4 | 16–22s | Feature 2 |
| 5 | 22–32s | Feature 3 (AIO) |
| 6 | 32–38s | Closing CTA |

### Fontconfig warnings
ffmpeg on Windows shows `Fontconfig error: Cannot load default config file` — harmless, video renders correctly.

### Output example
`seogod_v2.mp4` — 1920x1080, 38.85s, 1.5MB, libx264 crf=18, aac 192k

---

## Tool location
`jengo-system-private/tools/media/elevenlabs-tts.ps1` — PowerShell wrapper, reads key from vault.
