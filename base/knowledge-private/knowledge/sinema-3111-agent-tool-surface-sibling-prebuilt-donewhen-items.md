---
name: sinema-3111-agent-tool-surface-sibling-prebuilt-donewhen-items
description: Implementing Sinema task 3111 (agent tool surface) found its own HARD PREDECESSOR's unmerged PR had already built two of 3111's own Done-when items as a side effect of extending a shared file — plus two reusable techniques (real-ffmpeg lavfi test fixtures, single-pass loudnorm for a measure-only probe).
metadata:
  type: project
---

Implemented [[sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores]]'s
remaining genuinely-new work — `probe_media` and `ask_user` — as PR <github-org>/sinema#56, stacked
on task 3109's own open PR #52 (same reasoning as
[[sinema-3109-stack-on-sibling-doc-invited-extension]]: 3111 extends the identical
`AgentSessionService`/`AgentSessionModels.cs` PR #52 already created).

## A HARD PREDECESSOR only at 'review' can already contain several of YOUR OWN Done-when items

3111's own Done-when list names `probe_media`, `list_assets`, `publish`, `ask_user` as four
separate deliverables. By the time this session started, task 3109 (the HARD PREDECESSOR,
status `review`, PR #52 still open/unmerged) had already shipped `publish` in full — a working
`AgentSessionService.Publish` method plus its `POST .../publish` endpoint, workspace-containment
check included — purely because 3109's own scope (resumable transcript, workspace cleanup) needed
the session record to have *something* registering finished output, and the design doc already
specified `publish`'s exact contract. PR #52 had gone further still and also pre-built
`request_generation`, which belongs to a *different* sibling ticket (3178) entirely.

The standard UPSTREAM-DEPENDENCY check (is the predecessor in a terminal-success status?) says
`review` is good enough to proceed — but "good enough to proceed" is not the same as "nothing to
check before writing new code." Reading the predecessor's actual diff first turned a 4-item task
into a 2-item task, and skipping that check would have produced a duplicate/conflicting
`Publish` implementation that neither PR's merge could resolve cleanly.

**Generalizable check:** even when a HARD PREDECESSOR clears the terminal-status bar, read its
actual PR diff (not just its own ticket's Done-when list) before implementing anything your own
ticket names as a deliverable — a same-cluster sibling extending a shared file/class can
silently deliver pieces of your own scope as a byproduct of its own, especially on a board where
many tickets split off one design doc and share one service class (this board: `agent-sessions.md`
→ 3109/3110/3111/3116/3151/3152/3153/3178/3179, all touching `AgentSessionService`).
`list_assets` needed the identical treatment for a different reason — the design doc itself
declares it reused as-is, so grepping the actual `Program.cs` endpoint (not just trusting the
doc's prose) confirmed no new code was needed there either, same lesson as
[[sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores]]'s Finding 1.

## Real ffmpeg/ffprobe test fixtures via lavfi, generated at test time — no committed binary fixtures

`ProbeMedia`'s tests needed a real audio file to probe (streams, duration, measured loudness).
Rather than committing a binary fixture or mocking `Ffmpeg`, the test helper shells out to
`ffmpeg -f lavfi -i "sine=frequency=1000:duration=<n>" ... output.mp3` directly in the test's own
temp workspace directory, then asserts against the real ffprobe output. This is confirmed
practical on this orchestration host (ffmpeg/ffprobe both on PATH via chocolatey) and produces a
tiny, fast (~well under a second), fully deterministic fixture with zero repo footprint. Use
`-v quiet` on the generator call — same convention as `Ffmpeg.Probe`/`ExtractFrame` — to avoid
the stderr-pipe-fill risk [[sinema-3153-ffmpeg-stderr-deadlock-plus-playwright-nuget-cached-chromium]]
already documents for a longer transcode.

## Single-pass loudnorm is correct for a measure-only tool — don't reach for 3115's two-pass recipe here

[[sinema-3115-narration-loudnorm-apad-sync-pattern]] documents that a single-pass
`loudnorm=I=-16` lands several LU off a *target* and recommends ffmpeg's two-pass
measure-then-apply recipe. That guidance is about *hitting a target loudness precisely* — it
does not generalize to `probe_media`, whose job is only to *report where a file currently sits*,
never to normalize it. A single measurement pass (`loudnorm=print_format=json -f null -`,
parsing the last brace-delimited JSON block from stderr, same parsing approach 3115 uses) is the
right and suf­ficient tool here; running a second pass would produce a differently-processed
number for a tool whose contract is "tell me what ffprobe/loudnorm see", not "normalize this."
Don't let 3115's two-pass note read as "always two-pass" — check whether the caller needs an
accurate *target* (two-pass) or just a *current reading* (one pass) before applying it.

## Connections

- [[sinema-3109-stack-on-sibling-doc-invited-extension]] — the base-branch pattern this PR reused
  a third time on this board (3109→3152, 3111→3109)
- [[sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores]] — the
  refinement-stage analysis this PR executed against; Finding 1's "grep before trusting a doc's
  reuse claim" generalizes here to "grep before trusting a predecessor's Done-when list is
  exhaustive of what it built"
- [[sinema-3153-ffmpeg-stderr-deadlock-plus-playwright-nuget-cached-chromium]] — the
  RedirectStandardError deadlock pattern applied (correctly, this time) to the new
  `MeasureLoudness` helper
- [[sinema-3115-narration-loudnorm-apad-sync-pattern]] — the two-pass recipe this task
  deliberately did NOT reuse, and why
