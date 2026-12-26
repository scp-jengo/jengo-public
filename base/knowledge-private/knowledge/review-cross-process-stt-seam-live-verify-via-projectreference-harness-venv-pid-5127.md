---
title: Review: verify a "never run together" client-to-sidecar seam live with a ProjectReference console harness (and kill both Windows venv PIDs)
source: task 5127, <github-org>/jengo-assistant-gateway PR #10 (audio pipeline), review session 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [review, verification, python-sidecar, faster-whisper, dotnet-harness, windows-venv, pid]
relevance_to_jengo: Implementation sessions often write "client and server were never run together". In review that is one cheap harness away from a definite answer.
---

# The situation

PR #10 had a C# speech-to-text client (`OpenAiCompatibleStt`) and a Python faster-whisper sidecar (`tools/stt-sidecar/server.py`). Both sides were
tested against stubs/the python benchmark, and the implementer's own comment said "the two were never run together" (implementation_confidence 72).
The seam (multipart field names, WAV container, bearer header, error mapping) is exactly where such PRs break in production, and the 785
in-process tests structurally cannot catch it because they stub `ISpeechToText`.

# What worked (about 10 minutes, no changes to the repo)

1. Reuse the previous session's venv instead of installing again: `C:\temp\stt_venv_5127` (the repo README says `.venv` inside the tool dir, but the
   implementer had put it under `C:\temp`; `ls /c/temp | grep -i venv`). The SAPI-made clips `short.wav`/`long.wav` + reference `.txt` were in `C:\temp\stt5127`.
2. Throwaway console project OUTSIDE the repo (`C:\temp\rev<task>-harness`): `OutputType=Exe`, `ImplicitUsings=enable`, one `<ProjectReference>`
   to the Web SDK gateway csproj. Construct `OpenAiCompatibleStt(new HttpClient{BaseAddress=...}, Options.Create(opts), NullLogger<...>.Instance)`,
   run the real `AudioOptionsValidator` on the same options, strip the 44-byte WAV header to get raw PCM (the gateway wraps it again with `Pcm.ToWav`),
   call `TranscribeAsync`. Also run once with a wrong key to see the error mapping (401 -> `SttException`, `Transient=false`).
3. Start the sidecar with a key (`STT_API_KEY`) on a free port: `Start-Process -PassThru -WindowStyle Hidden -RedirectStandardOutput/-Error`,
   poll `/health`, then resolve the real PID with `Get-NetTCPConnection -LocalPort <p> -State Listen`.

Result: exact transcripts for both clips, key accepted, wrong key = non-retryable 401. No finding, but now it is evidence instead of a hope.

# Gotchas

* **Windows venv `python.exe` is a launcher.** `Start-Process -PassThru` returned PID 21552, the listener was a different python PID (7600). Stop
  BOTH by PID (never by image name, other sessions run python too), then check the port has no listener.
* Wall-clock STT times on this shared host are not benchmark material: a 2.4 s clip with `tiny` took 12-19 s here (doc's idle-ish number: about 1.2 s)
  because ~16 dotnet processes were competing for 6 logical CPUs. Quote them as worst case, and note that they come close to a 20 s default timeout.
* A full `dotnet test` under that same load failed one timing-heavy stress test once (8 devices x 25 commands, 10 s per-message timeout) and passed
  6 reruns afterwards. Before calling a one-off failure a product bug, rerun the single test class a few times and check the host load; report it as
  a load-sensitive test, not as a defect, and do not claim more than you measured.
* Review checklist items that came out clean on this PR and are worth reusing for any WebSocket/device-token endpoint: client and server halves share a
  repo, so compare the real client serializer (`Wire.cs`) with the server DTOs field by field (here: hello, stream.start/end, ack/reject names);
  the protocol-level ack must be written before any later message about the same command (the `AckSent` gate); the dedupe ledger is intentionally
  keyed to "received whole and queued", which makes reply delivery at-most-once (a reply is dropped if the device is offline at that moment) - name
  that as a follow-up instead of blocking.

# Links

* Existing pattern for the harness itself: `jengo-system-private/CLAUDE.md` (ProjectReference console harness bullets, 2026-08).
* Task 5127 review comment on JengoWork carries the merge (a006b6e) and the open points.
