---
title: Verify coachingplatform's built SPA locally despite its production base-path, plus deterministic Whisper testing via Windows SAPI TTS
source: task 917, 2026-08-29, coachingplatform/Coach OS
type: discovery
date_integrated: 2026-08-29
tags: [headless-verification, playwright, vite, whisper, sapi, coachingplatform]
relevance_to_jengo: reusable technique for verifying backend-served SPA features on this repo (and any repo whose vite `base` is set for a production reverse-proxy subpath), plus a general offline method for testing any speech-to-text pipeline without a real microphone
---

# coachingplatform: local browser-verify despite production base-path; deterministic Whisper test via SAPI

## Core Claims

1. coachingplatform's frontend build (`vite.config.ts`) sets `base` from `tools/deploy.config.json`
   (`/coaching/`), matching its production reverse-proxy path
   (`/coaching/...`). The built `wwwroot/index.html` therefore hardcodes
   asset `<script src>`/`<link href>` as `/coaching/assets/...`.
2. Running the real compiled backend directly with `dotnet run` (no IIS/reverse-proxy in front, as
   on this orchestration host) serves everything at plain `/`, not `/coaching/` — so navigating to
   `/coaching/app` in a browser 404s on every JS/CSS asset, and navigating to `/app` loads a blank
   page with no assets requested at all. Both look like "the app is broken" but are purely a local
   base-path mismatch, unrelated to any code change under test.
3. Fix: don't test the built `wwwroot` output directly. Run `npm run dev` (vite dev server, default
   port 5173) instead — vite's dev server correctly serves everything under the SAME `base` used at
   build time, so `http://localhost:5173/coaching/app` renders correctly. Vite's own dev proxy
   (`server.proxy['/api']` in `vite.config.ts`) is hardcoded to `http://localhost:5188` — start the
   real `dotnet run` backend on exactly that port so `/api/*` calls reach it transparently.
4. A Whisper/hallucination-filter server endpoint is deterministically testable with ZERO real
   microphone, browser, or paid TTS API: Windows' built-in SAPI
   (`System.Speech.Synthesis.SpeechSynthesizer`, PowerShell) generates a real, valid speech WAV file
   completely offline. Only one voice is installed on this host (`Microsoft Zira Desktop`, en-US) —
   fine for testing transcription mechanics/filters, since content language doesn't matter for
   proving the pipeline works.
5. A synthetic silent WAV (write N seconds of zeroed 16-bit PCM samples with a hand-built RIFF/WAVE
   header) is the deterministic negative-case counterpart — feeds the exact "silence must produce no
   text, no hallucinated content" acceptance criterion without needing a quiet room or a real mic.

## Architecture / Mechanism

Local verification recipe for a coachingplatform feature that needs BOTH a real backend call (e.g.
an OpenAI-backed endpoint) AND a real rendered page:

```
# 1. Real speech WAV via SAPI (no mic, no API key needed for the audio itself)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SetOutputToWaveFile("C:\temp\speech.wav")
$s.Speak("Hello, this is a test.")

# 2. Silent WAV for the negative case — 3s of zeroed 16-bit PCM, 16kHz mono, real RIFF/WAVE header
# (hand-build with BinaryWriter — see task 917's session for the exact byte layout)

# 3. Backend on the vite proxy's hardcoded target port
OPENAI_API_KEY="<real key from vault>" dotnet run --urls "http://localhost:5188"

# 4. Frontend dev server (respects the production `base`, unlike the built wwwroot output)
npm run dev   # -> http://localhost:5173/coaching/...

# 5. curl the endpoint directly for a deterministic pass/fail (bypasses browser entirely)
curl -X POST http://localhost:5188/api/transcribeer -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: audio/wav" --data-binary @C:/temp/speech.wav

# 6. Playwright against the vite dev server for the real click-flow, with a fake media device
#    so getUserMedia()/MediaRecorder actually run (no permission prompt needed):
#    chromium launch args: --use-fake-device-for-media-stream --use-fake-ui-for-media-stream
#    context = browser.new_context(permissions=['microphone'])
```

Seeded demo accounts for local testing exist in the app's own seed code (default demo tenant,
one participant and one coach account; see `Seed.cs`). Login via `POST /api/auth/login` with `{"gebruikersnaam","wachtwoord","tenant"}`.

## Implications for Jengo

- Before assuming a repo's built static SPA output is directly servable by its own backend locally,
  check `vite.config.ts` for a non-root `base` — a production reverse-proxy subpath silently breaks
  local direct-Kestrel serving with no error message pointing at the real cause (looks like "app is
  broken", is actually "wrong URL for this serving mode").
- `npm run dev` is not just a faster iteration loop — it is sometimes the ONLY way to browser-verify
  a repo like this locally, because it's base-path-correct in a way the production build artifact
  isn't when served without its real reverse proxy in front.
- Windows SAPI (`System.Speech.Synthesis`, always available, zero setup) is a general-purpose,
  offline, deterministic real-audio generator for verifying ANY speech-to-text pipeline on this
  host — not just Whisper, not just this repo. Prefer it over skipping the audio-level check or
  mocking the transcription response.

## Connections to Existing Knowledge

- Extends the existing `Browser MCP / Playwright` bullet list in `jengo-system-private/CLAUDE.md`
  (many prior entries document repo-specific no-browser-needed / transient-Playwright verification
  recipes; this is the same family, specific to coachingplatform's vite `base` setup).
- Complements `jengo-knowledge-private/knowledge/whisper-transcription-prompt-language-bias-869-task400.md`
  (JengoWork task 400, jengo-live-meeting) — that entry generates cross-language audio via OpenAI's
  own paid TTS API (`/v1/audio/speech`); this one shows the zero-cost, fully offline alternative
  (Windows SAPI) for cases where real language accuracy doesn't matter, only pipeline correctness.
- Related coachingplatform entry: `headless-verify-spa-client-only-feature-via-bare-vite-dev-no-backend-918.md`
  (task 918, same board, one day earlier) — that task's feature needed NO backend at all; this one
  needed a real backend AND hit the same base-path trap that task's bare-`vite-dev` approach
  incidentally sidestepped by not needing to navigate to a real backend-served route.

## Actionable Takeaways

- Added a bullet to `jengo-system-private/CLAUDE.md`'s Browser MCP/Playwright pattern list.
- Future coachingplatform sessions needing local browser verification should reach for
  `npm run dev` + backend-on-5188 first, not attempt to serve the built `wwwroot` directly.

## Update 2026-08-29 (task 916) — correction: `npm run dev` under the default `/coaching/` base still 404s on every API call, including login

Claim 3 above ("vite's dev server correctly serves everything under the SAME base... renders
correctly") is only true for the PAGE SHELL and static assets. It is **false for API calls** —
confirmed on task 916 (SSE streaming chat), and it is almost certainly what silently broke an
earlier abandoned session's own login-verification attempt on the same worktree (its screenshot
showed "Inloggen lukte even niet" against a fake test account — looked like a bad test account,
was actually this bug).

**Root cause:** `frontend/src/lib/api.ts` computes `const BASIS =
import.meta.env.BASE_URL.replace(/\/$/, '')` — under the default build config this is `/coaching`
(from `tools/deploy.config.json`), and every `fetch()` call in the app is `fetch(BASIS + pad, ...)`,
e.g. `fetch('/coaching/api/auth/login', ...)`. `vite.config.ts`'s dev proxy is
`server.proxy: { '/api': 'http://localhost:5188' }` — a literal prefix match on `/api`, which
`/coaching/api/auth/login` does NOT start with. Vite's dev server serves the HTML/JS/CSS shell
fine under `/coaching/...` (that part of claim 3 holds), but every API call the app makes 404s
against the dev server itself (never reaches the proxy, never reaches the backend) — the frontend
then renders its own generic "unavailable" error, which for the login form specifically appears
as `Inloggen lukte even niet`, indistinguishable from a real bad-credentials or backend-down error.

**Fix, not a workaround:** start `npm run dev` with `YYS_BASE=/` (matching the existing
`YYS_BASE`-for-production-builds convention this repo already uses elsewhere — see the
Git-Bash-mangles-YYS_BASE warning in `vite.config.ts`'s own comment and multiple AGENT_PROGRESS.md
entries). With `YYS_BASE=/`, `BASE_URL` becomes `/`, `BASIS` becomes `''`, every fetch call becomes
a bare `/api/...`, and the vite proxy matches correctly. Set it via PowerShell (Git Bash mangles a
literal `/` value inconsistently across shells on this host — don't risk it, use the
already-established PowerShell convention):
```powershell
$env:YYS_BASE = "/"
npm run dev   # -> http://localhost:5174 (or whatever port vite picks), navigate WITHOUT /coaching prefix
```
Then treat every subsequent route/URL in the browser test as base-root, not `/coaching/...` (e.g.
`http://localhost:5174/login`, not `http://localhost:5174/coaching/login`).

**Practical impact:** this cost real time on task 916 — a first Playwright pass against the
documented `npm run dev` (no `YYS_BASE`) + `/coaching` URL recipe from this file's own claim 3
reproduced the exact same false "Inloggen lukte even niet" failure the abandoned prior session had
already hit and given up on, before the `LOGIN RESPONSE: 404 http://localhost:5174/coaching/api/auth/login`
network trace (via a `page.on("response", ...)` listener) revealed the real cause.

See [[abandoned-worktree-verification-evidence-in-temp-not-committed-916]] for the broader session
this correction came from.

## Update 2026-09-07 (task 1833) — `MSYS_NO_PATHCONV=1` makes `YYS_BASE=/` safe from Git Bash too

The prior update above says to set `YYS_BASE` via PowerShell "don't risk it" in Git Bash, because
MSYS path-conversion rewrites a bare `/` value into a Windows path
(`C:/Program Files/Git/...`) before Node ever sees it — confirmed again this session, first
attempt: `YYS_BASE=/ npm run dev` produced `"base" option should start with a slash` and Vite fell
back to the wrong port. Setting `MSYS_NO_PATHCONV=1` as an additional env var on the SAME command
suppresses that conversion and lets Git Bash set `YYS_BASE=/` correctly with no need to switch to
PowerShell:
```bash
MSYS_NO_PATHCONV=1 YYS_BASE=/ npm run dev -- --port 5173
```
This is a narrow, one-shot fix scoped to a single command's env vars — it does not change how MSYS
rewrites paths for any other argument in the same or later commands, so it's safe to reach for
whenever a Bash-only session needs `YYS_BASE=/` without round-tripping through PowerShell. Also
confirmed independently useful for the full round trip this session needed: after logging in via a
seeded coach account and exercising a Settings-page change through the real UI (select + Save),
reloading in a FRESH Playwright browser CONTEXT (not just a fresh tab — `browser.new_context()`,
so no `localStorage` carries over) is what actually proves a server-driven default took effect for
a brand-new visitor, as opposed to a stale client-side language choice masking the real behavior.
