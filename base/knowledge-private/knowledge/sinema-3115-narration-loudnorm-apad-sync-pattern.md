---
name: sinema-3115-narration-loudnorm-apad-sync-pattern
description: Implementing Sinema task 3115 (narration building block) — two reusable ffmpeg/Python patterns, two-pass loudnorm targeting and apad-based tail-silence padding for audio/video sync, that any future TTS-based building block on this repo should reach for.
metadata:
  type: project
---

Implemented [[sinema-3115-narration-building-block-reverse-predecessor-lookup]] as
`tools/narration.py` + `tools/verify-narration.py` (PR <github-org>/sinema#55). Two patterns
worth keeping for the next TTS/audio building block on this repo (recipe 3114 is the next
consumer; a future ElevenLabs-backed narration source, per agent-sessions.md's still-open
"ElevenLabs has no implementation yet" question, would reuse both).

## Pattern 1: two-pass ffmpeg loudnorm from Python, not a single dynamic pass

A single-pass `loudnorm=I=-16` filter uses dynamic normalization and can land several LU
off target (confirmed: a naive single pass on a 4-clip test track landed at -19.9, not
-16). The fix is ffmpeg's own documented two-pass recipe, done in-process:
1. Measure: run `-af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -`, parse the
   JSON block out of stderr (`stderr.rfind("{")` / `rfind("}")` — ffmpeg writes it as the
   last brace-delimited block, mixed in with normal log lines, no clean stdout channel for it).
2. Apply: re-run with `measured_I`/`measured_TP`/`measured_LRA`/`measured_thresh` from step
   1 plus `offset=<target_offset>:linear=true` fed back into the SAME filter. This lands
   within ~0.2 LU of target (confirmed -16.2 vs -16.0 target, repeatedly).
Re-running the measurement pass on the OUTPUT file afterward (not trusting the two-pass
apply's own `output_i` claim) is the honest way to report "after" loudness — that's what
`verify-narration.py`'s check actually asserts against.

## Pattern 2: `apad` per-clip, THEN concat demuxer — not silence-file interleaving

The task's timing model is "on-screen duration = audio + a configurable tail" (a trailing
pause after speech, before the next segment/slide). To make a SINGLE concatenated audio
track whose timeline stays in sync with a video built from those per-segment durations, the
tail has to become real silence IN the audio track, at the end of every segment (including
the last, so `sum(segment_duration) == final_track_duration` holds as a clean, testable
invariant).

Two ways to do this; only one is robust:
- ❌ Generate a shared silence clip once, interleave `seg1, silence, seg2, silence, ...` in
  the concat demuxer's filelist. Fragile: edge-tts's own mp3 output and a separately-generated
  silence clip don't reliably share the same internal codec parameters, and the concat
  demuxer's default `-c copy` mode is sample-format-sensitive about that.
- ✅ Pad EACH clip individually first — `ffmpeg -i seg.mp3 -af apad=pad_dur=<tail> -ar 24000
  -ac 1 -c:a libmp3lame -q:a 2 seg_padded.mp3` — which both appends the silence AND
  re-encodes every clip to one consistent format. The concat demuxer's `-c copy` step is
  then a straightforward byte-level stitch, no per-clip format mismatch possible by
  construction. `apad`'s `pad_dur` is sample-accurate enough that segment-level ffprobe
  durations match the JSON timing to within milliseconds.

## Connections

- [[sinema-3115-narration-building-block-reverse-predecessor-lookup]] (refinement-stage
  predecessor analysis this PR executed against)
- docs/agent-sessions.md reference-run steps 5/6/8/9 (the source of the -16 LUFS / 0.9s
  tail / ~13-word SRT numbers this implementation matches exactly)
