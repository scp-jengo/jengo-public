---
title: view_image (Sinema task 3112) — PyMuPDF already provisioned on this host, dpi must be int, and Claude's 1568px threshold as the split trigger
source: JengoWork task 3112 (Sinema, <github-org>/sinema)
type: discovery
date_integrated: 2026-09-17
tags: [sinema, pymupdf, pdf-rendering, msbuild, claude-vision, view-image, agent-tool-surface]
relevance_to_jengo: reusable pattern for any future task rendering a PDF page to an image on this dev-server host, or building a "render then let the agent look at it" tool
---

# view_image tool: PDF-to-PNG rendering findings

## Core Claims

1. **PyMuPDF (`fitz`) is already installed on this orchestration host** (`pip show pymupdf` → 1.28.0,
   bundling MuPDF 1.29.0), confirmed independently of task 1025 ("Provision the Python analysis
   runtime on the dev server"), which is `planned` status and scoped ONLY to faster-whisper +
   PySceneDetect. A task description that says "reuse an existing renderer, else task 1025's
   Python runtime" can be misread as "blocked until 1025 ships" — check what's ACTUALLY installed
   (`python -c "import fitz"`) before assuming a predecessor task gates a Python-based feature.
   Confirmed again: this host (<dev-server-ip>) is the same box every orchestration session runs on
   — no SSH hop needed to check `pip list` here, see `[[dev-server-is-localhost]]`.

2. **PyMuPDF's `Page.get_pixmap(dpi=...)` requires a plain Python `int`, not a `float`.** Passing
   `dpi=150.0` (the natural result of `float(sys.argv[N])` when the caller sends the value as a
   string like `"150"`) raises `TypeError: in method 'fz_pixmap_xres_set', argument 2 of type
   'int'` — a SWIG-wrapped-C-function type-strictness error with no hint in the message that the
   fix is `dpi=round(float(dpi_arg))`. This will bite anyone piping a numeric CLI arg into
   `get_pixmap` without an explicit int cast.

3. **MSBuild's `<None Include="subdir\file.py" CopyToOutputDirectory="PreserveNewest" />` (no
   `Link=`) copies the file to `bin/<config>/<tfm>/subdir/file.py`, preserving the relative
   subfolder** — it does NOT flatten into the output root the way a same-named file directly in
   the project root would. Every existing example in this Sinema.Api.csproj (the `docs/*.json`
   schema files) works because they ALSO carry an explicit `Link="filename.json"` attribute,
   which is what actually flattens the path. Skipping `Link=` on a new `scripts/foo.py` entry
   silently ships the file to the wrong place relative to `AppContext.BaseDirectory` — the build
   succeeds, the file IS copied, and only a runtime "process exits because the script path doesn't
   exist" failure reveals it.

4. **Claude's own vision API long-edge resize threshold (1568px) is a well-justified, reusable
   legibility-threshold constant** for any "render this and let the agent look at it" tool: an
   image larger than 1568px on its long edge is already downscaled by the vision API before the
   model ever sees it, which is the EXACT illegibility failure a tool like `view_image` (or any
   future screenshot/PDF/chart-inspection tool) exists to prevent. Using 1568 as the split
   trigger — rather than an arbitrary round number — means the tiling logic activates exactly when
   the vision API's own auto-downscale would otherwise kick in.

## Architecture / Mechanism

`view_image`'s pipeline, once resolved to a single "source" PNG (direct image / PDF-page-render /
extracted-video-frame): probe dimensions via `ffprobe` (works fine on a still PNG too — it reports
one video-codec stream with width/height, same as for a real video), then if either dimension
exceeds 1568, tile via a pure row-major `ceil(width/1568) x ceil(height/1568)` grid and crop each
tile out with ffmpeg's `crop=w:h:x:y` filter (real crop, never a resize/downscale).

## Implications for Jengo

- Before treating "task 1025's Python runtime" (or any similarly-worded "planned infra" ticket) as
  a hard blocker for a Python-dependent feature, check what's ACTUALLY on the host — a planned
  ticket's scope is often narrower than its title suggests, and a needed library can already be
  present for unrelated reasons (this host accumulates Python packages across many prior tasks).
- Any future PyMuPDF `get_pixmap` call anywhere in this codebase (or any other project) needs an
  explicit int cast on `dpi` — don't rediscover this the hard way.
- Any future `<None Include>` in this csproj (or a sibling repo with the same schema-shipping
  convention) needs `Link=` if the source file lives in a subdirectory and the consumer expects it
  flattened into `AppContext.BaseDirectory`.
- 1568px is worth reaching for by default as "the" legibility/split threshold on any future
  vision-facing render tool in this codebase, rather than re-deriving a number per ticket.

## Connections to Existing Knowledge

- `[[sinema-3109-stack-on-sibling-doc-invited-extension]]` — same base-branch stacking pattern
  reused a third time (3109→3152, 3111→3109, now 3112→3109).
- `[[sinema-3178-review-status-predecessor-not-merged-stricter-bar]]` — same predecessor (3109)
  still unmerged at time of this task; this ticket's own Done-when language ("paths resolve
  relative to that session's workspace") did NOT use "merged" language, so `review` status was
  sufficient to proceed per the generic bar, unlike 3178's stricter case.
- `[[dev-server-is-localhost]]` — the host-identity fact that made "check what's
  installed locally" the right first move instead of treating task 1025 as gating.

## Actionable Takeaways

- `python -c "import <module>"` is a near-zero-cost check to run before assuming a "planned"
  infra ticket blocks a Python-dependent feature.
- Cast to `int` explicitly before any PyMuPDF `dpi=` argument.
- Always pair a subdirectory `<None Include>` with `Link=<flat-filename>` when the consumer code
  expects the file directly under `AppContext.BaseDirectory`.
- Default to 1568px as the "must split, not downscale" threshold for any Claude-vision-facing
  render tool.
