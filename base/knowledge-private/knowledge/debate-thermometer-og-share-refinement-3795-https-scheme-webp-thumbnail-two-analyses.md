# Debate Thermometer: first refinement pass (task 3795, OG meta + share buttons)

**Date:** 2026-09-20 | **Board:** JengoWork 73 | **Level:** 1 (project map + gotchas)

## Project map (no prior knowledge doc existed)
- Repo `<github-org>/debate-thermometer`, **master only, no develop**. Local `C:\projects\debate-thermometer` (Flask: app.py, auth.py, pipeline.py, storage.py, templates/index.html + report.html).
- Live: `https://<dev-host>/debat/` behind IIS. Deployed copy `C:\deployed\debate-thermometer` (waitress, `start-service.cmd` sets `BASE_PATH=/debat` and `FORCE_HTTPS=1`). Reports live as `data/reports/<video_id>.json` + `.html` snapshot; `/debat/health` returns the report count.
- `git fetch origin` with the ambient GH token returned "Repository not found" (private repo): the local clone can be stale, use <ci-account> creds before trusting `git log`.
- Board 73 cluster 3793-3799: video player (3793), canonical report URL + copy link (3794), OG/share (3795), UI i18n (3797), per-language analyses (3798), report translation (3799). 3794 is the hard predecessor for 3795; 3797/3798 are soft couplings (strings, og:locale).

## Gotchas the OG/share spec had to encode
1. **`url_for(_external=True)` yields `http://` behind the IIS proxy.** `auth.py` already works around it (`_scheme="https"` when `FORCE_HTTPS=1`); OG `og:url`/`og:image` and share links need the same helper, and local Flask tests cannot show the bug, only a curl against the live route can.
2. **Stored `meta.thumbnail` is a `vi_webp/.../maxresdefault.webp` URL.** WebP is unreliable in chat unfurlers; `https://i.ytimg.com/vi/<id>/maxresdefault.jpg` returned 200 image/jpeg (hqdefault.jpg is the always-present fallback).
3. **Each report holds two analyses** (`debat` = comments, `gesprek` = transcript) with different temperatures (38 vs 8 on one real report). `storage.list_reports()` prefers `debat`; the OG description must use the same rule or the card contradicts the list.
4. **Verdict winner can be the literal string `niemand`**; "Winner: niemand" reads wrong, needs a "no clear winner" phrase.
5. **The snapshot HTML is rendered in a background thread** (`_run_job`, app context only, no request), so absolute URLs are impossible there: OG tags and share bar stay out of `snapshot=True`.

## Process notes
- The Write tool refused `C:/` root (EPERM); working-directory paths work, and Bash + Python must use the same explicit `C:/...` path.
- Description hard cap 2485 chars: first draft was 2966 and needed three trim rounds. Draft the Technical notes as 4-5 one-liners from the start.
- The task text said "backlog until the copy-link task is done"; per the refinement protocol that becomes a HARD PREDECESSOR line + first Done-when item and status `refined`, with a comment asking not to promote to todo before 3794 merges.
