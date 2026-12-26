# Wave (board 76) task 4030: the "economic calendar" port - the source is a news feed with a substring tagger plus invented scheduled events, and NSSM env is wiped on every deploy

**Date:** 2026-09-24. **Task:** JengoWork 4030, backlog -> refined. Value 5, effort 5 (seed 3), intent 68 (seed 85).

## What the ticket said
"Port backend/src/services/economicEvents.ts + routes/v1/economicEvents.ts and the EconomicCalendar panel from wave-1.0 into the clean stack. Finnhub API key via NSSM env (FINNHUB_API_KEY), hide panel when unset."

## What the source actually was
- **Not a calendar.** `fetchFinnhub` calls Finnhub `/news?category=general|forex|crypto` and maps headlines to "events". The panel is a news feed (tabs All/Breaking/Economic/Markets/Crypto, "News refreshed" toast).
- **Substring tagger.** `mapNewsToEvent` is an else-if chain of unanchored regexes. Replay (strip the imports with sed, run on Node 24 which strips TS types): "FedEx shares jump" -> fed_speech/high, "Goldman Sachs raises target" -> commodity_news, "new software update" -> geopolitical/high (`war` in "software"), "Steve Jobs biopic" -> unemployment/high (`jobs`). Whole-word matching is a Done-when.
- **Invented events.** `generateScheduled()` hard-codes FOMC/CPI/NFP/jobless claims with forecast and previous numbers (FOMC "5.25%-5.50%", the 2023-24 range) on guessed dates (FOMC = next Wednesday at least 21 days out, CPI on the 12th, NFP first Friday of next month) using the server's local timezone. Marked "high" importance and stored next to real news. Replay on 2026-09-24 gave FOMC 2026-10-21 and NFP 2026-10-02. In a trading dashboard that is fabricated data shown as fact. Spec: no hard-coded events at all; upcoming releases only from Finnhub's own calendar feed.
- **Supabase persistence** (delete old, dedupe by title+hour key, insert, read back) and a Supabase fallback in the hook: not portable, the live backend has no DB. Replaced with an in-memory TTL cache like `routes/signals.ts` (5 min, stale up to 1 h).
- wave-1.0 hit Finnhub 3 times per request with the key in the query string. Spec: server cache, and the key as `X-Finnhub-Token` header so it never lands in a URL or log.

## The deploy trap that is easy to miss
`deploy-wave.py` runs `nssm set WaveBackend AppEnvironmentExtra PORT=... NODE_ENV=... STATIC_DIR=... IAM_*` on EVERY deploy. `AppEnvironmentExtra` replaces the whole set, so a `FINNHUB_API_KEY` set by hand on NSSM is silently gone after the next deploy, the panel hides, and nothing errors (hide-when-unset is the designed behavior, so it looks healthy). Any env-var-gated Wave feature (also 3979/3978 MT5 tokens) needs the deploy script changed to append the var from the vault, skipping it when the vault has none.

## Decisions in the refined spec
- Stayed `refined`, not needs-input: the design degrades gracefully (news always, calendar section only when the key can read it), so the open cost question (premium Finnhub plan or another calendar source) is not a blocker.
- `GET /api/v1/economic-events` answers 200 `configured:false` when the key is unset, so the frontend hides the panel without interpreting errors. Upstream failure with a key is a visible error state, not hidden: unset = hide, broken = show error.
- `FINNHUB_BASE_URL` (default finnhub.io) as the seam for a local stub in Playwright, since no key was on hand.
- Alert sounds/settings and NewsDetailSheet belong to 4031; Unsplash hotlinked category images dropped; Intl instead of date-fns (live frontend has no date-fns/shadcn).

## Unverified (said so in the ticket)
- `/calendar/economic` on a free Finnhub key: believed premium-only, not confirmed (no key in the vault that I could identify; vault search does not filter). The spec treats 401/403 there as "no calendar".
- Response shape of the calendar endpoint: to be contract-tested against the real key.

## Connections
- Sibling pattern: [wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984](wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md), [wave-board76-support-resistance-4035-keylevels-panel-was-mock-data-only-the-algorithm-is-portable](wave-board76-support-resistance-4035-keylevels-panel-was-mock-data-only-the-algorithm-is-portable.md), [wave-board76-ict-panel-4033-source-is-real-but-replay-found-unreachable-branch-constant-flags-and-repaint](wave-board76-ict-panel-4033-source-is-real-but-replay-found-unreachable-branch-constant-flags-and-repaint.md).
- Overlaps: 4031 (alerts), 3987 (sentiment may reuse the news fetcher), 4033/4035/4036/4037 (all edit Dashboard.tsx), 3967 (vault for Wave secrets).

## Actionable takeaways
1. On a "port from wave-1.0" ticket, read what the named file actually calls (here: /news, not a calendar) and replay its pure functions against adversarial inputs before writing Done-when. Takes two minutes with sed + `node x.mts`.
2. A "generated/scheduled/default" data block in a trading source is a fabrication risk: list every hard-coded number and decide keep/derive/drop explicitly.
3. For any env-gated feature on a service whose deploy script does `nssm set ... AppEnvironmentExtra`, put "the deploy script keeps the var" in Done-when.
