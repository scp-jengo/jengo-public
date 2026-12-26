---
title: Jengo Audio System - Frequency Architecture for Focus and Relaxation
type: constitutional-synthesis
date_integrated: 2026-05-05
tags: [audio, frequency, binaural, gamma, focus, relaxation]
importance: medium
---

# Jengo Audio System

## Core Principle

Small Python scripts generate short stereo WAV files (numpy, 44100 Hz, 16-bit) that layer sine tones, a gamma-rate pulse and slow amplitude modulation, for use as background audio during work or rest. The frequency choices follow popular "solfeggio" and binaural-beat conventions. The effects claimed for those conventions (pain relief, tissue repair and so on) are not scientifically established; treat the files as ambience, not as treatment.

---

## Architecture Pattern (all scripts)

```
1. Print a short intention text line by line (keeps the script simple and gives feedback)
2. Generate frequency arrays with numpy
3. Apply breath/pulse AM modulation
4. Apply fade in/out envelope
5. Write stereo WAV (44100 Hz, 16-bit)
6. Play via Windows cmd start
```

---

## Frequency Library

### Relaxation
| Frequency | Notes |
|-----------|-------|
| 174 Hz | Lowest solfeggio tone, warm foundation |
| 285 Hz | Mid-low tone |
| 528 Hz | Commonly used "coherence" tone |
| 963 Hz | Background layer, very low amplitude |

### Focus / Activation
| Frequency | Notes |
|-----------|-------|
| 396 Hz | Base tone for work audio |
| 741 Hz | Upper tone for work audio |
| 852 Hz | Candidate for a future variant |

### Universal Layer
| Frequency | Notes |
|-----------|-------|
| 40 Hz | Gamma-rate pulse, present in all scripts |

### Binaural Beats (requires headphones)
| Beat | State | Implementation |
|------|-------|----------------|
| 10 Hz alpha | Relaxed, receptive | L=174, R=184 |
| 12 Hz alpha-beta | Alert, receptive | L=528, R=540 |
| 18 Hz beta | Focus, flow | L=396, R=414 |

---

## Scripts

### General relaxation script
- Core: 528 Hz + 1056 Hz (octave) + 1584 Hz (octave+fifth)
- Binaural: 12 Hz (L=528, R=540)
- Crown layer: 963 Hz
- Gamma: 40 Hz
- AM: 0.1 Hz (10s breath cycle)
- Duration: 60s

### Long relaxation script
- Core: 174, 285 and 528 Hz
- Binaural: 10 Hz alpha (L=174, R=184; L=285, R=295; L=528, R=538)
- Gamma: 40 Hz
- AM: 0.08 Hz (12s cycle, deeper breath)
- Duration: 90s

### Focus script
- Core: 396 Hz and 741 Hz
- Binaural: 18 Hz beta (L=396, R=414; L=741, R=759)
- Gamma: 40 Hz (more prominent than in the relaxation scripts, 0.10 amplitude)
- AM: 0.15 Hz (faster, energizing, 6-7s cycle)
- Fade: 2s (shorter entry for activation not relaxation)
- Duration: 60s

---

## Design Principles

**Relaxation vs. activation:**
- Relaxation: slow AM (0.08-0.10 Hz), long fade (3-4s), low binaural (10-12 Hz), lower frequencies (174-528)
- Focus: faster AM (0.15 Hz), short fade (2s), high binaural (18 Hz), sharper frequencies (396-741)

**Harmonic series:**
Where possible, layer the octave and fifth above the fundamental (528 -> 1056 -> 1584). Integer multiples sound consonant and stable.

**Binaural note:**
Full binaural effect requires headphones. Without headphones, L/R channels mix in air before reaching the ears and no beat frequency is perceived. The mono frequencies still play without headphones.

---

## Next Candidates

- Sleep audio: delta binaural (2-4 Hz), 528 Hz primary, very slow AM
- Creativity: theta binaural (6-7 Hz), 852 Hz, 528 Hz
- Calm audio: 396 Hz, alpha binaural (8-10 Hz), 432 Hz
