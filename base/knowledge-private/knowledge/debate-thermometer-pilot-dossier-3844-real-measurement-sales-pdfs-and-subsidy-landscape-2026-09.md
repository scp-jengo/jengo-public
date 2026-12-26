# Debate Thermometer 3844: pilot dossier from real measurements, and the Dutch journalism-subsidy landscape (2026-09-23)

**Date:** 2026-09-23 - task 3844 (board 73, <github-org>/debate-thermometer) - deliverables in `sales/debat-thermometer/` (commit 899755de), CONCEPT, waiting on the owner's go.

## What the task was and how it was built
A sales dossier (NL one-pager, 3 sample PDFs from real measurements, 15-minute demo script, subsidy concept) with no code change in the product repo, so no PR: the deliverable is committed straight to the shared `jengo-knowledge-private` repo (exact-path `git add`, other sessions' untracked files ride along otherwise) and attached to the task.

## Recipe: sample PDFs from live data, safely
- The live app (`<dev-host>/debat/`) shows insights and the print report only to logged-in users, so anonymous scraping cannot produce them.
- `build_sample_reports.py`: copy `data/reports` (minus `history/`) to a temp dir, set `DEBAT_DATA_DIR` + `DEV_FAKE_LOGIN=1`, import `app` from a **detached read-only worktree of fetched master**, put a non-admin user in the Flask test-client session (`session_transaction`), GET `/report/<vid>/print`, render with Playwright `page.pdf(prefer_css_page_size=True, print_background=True)`. The copy matters: `engagement_benchmark` ranks against ALL measurements, so the percentile line needs the whole set, and the live data must never be written.
- `app.py` imports `yt_dlp` at load; the print route never uses it, so a stub module keeps the script runnable in any python with flask + playwright (deploy venv has flask but not playwright; system python has playwright but not yt_dlp).
- Verify like a reader: PyMuPDF page count, chars per page, `\ufffd` count, absence of the confidential marker/advice text, and a montage image of all pages. The terminal shows `Isra?l` for UTF-8 titles; that is console encoding, the PDF text had 0 U+FFFD.
- Pick samples by story, not by score: one local story turned national (fits a regional broadcaster), one broadcaster's own video with critical framing feedback, one "no spark" case (0.63 comments per 1000 views). Check each candidate's `gesprek` section: the NOS video had no usable captions, so "Het gesprek" reads "niet te beoordelen"; keep it but say so.
- Only comment text + like counts reach the LLM (`pipeline.py` comment-prompt builder), no usernames, and raw comments are never stored; that is the honest AVG answer for the pitch. The sample is the top-liked comments plus up to 5 replies each, not random, so the limits line must say so.

## Subsidy landscape as of 2026-09-23 (verify again before acting; dates move)
- **SvdJ "Onderzoek naar de journalistieke praktijk: open aanvraag 2026-2027"**: 1 Sep - **9 Nov 2026 23:59**, EUR 25k-75k, 6-12 months, decision within 12 weeks. Only a *research institution* may apply (educational institution, commercial research bureau, consultancy, collective, or ANBI NGO with research as main activity) and **at least two journalistic titles** must each endorse the question separately. SvdJ gets a perpetual non-exclusive right to publish the report. A tool vendor is therefore the tech partner, never the applicant; a single-broadcaster 3-month pilot does not qualify as such.
- **RPO "Subsidieregeling innovatie en samenwerking regionale publieke media-instellingen" (BWBR0042075) EXPIRED 1 April 2024.** Web search summaries still describe it as if active; only the wetten.overheid.nl page showed the expiry. The regional broadcasters' route now is the 2026-2030 concession (extra EUR 6M/year digital acceleration, Data team, Transformation team, AI Club): a partnership through a broadcaster, not an application.
- SvdJ Accelerator: EUR 600k for 6 teams, external experiment costs only, KvK-registered, window 10 Feb - 23 Mar 2026 (closed; next unannounced). SvdJ Incubator (digital autonomy) closed Jan 2026. SIDN fonds Pioniers up to EUR 10k rolling but must serve a "strong internet"; themacalls are for legal entities and none is open.

## Traps
1. **JengoWork native attachment upload takes the NUMERIC task id**: `POST /api/items/3844/attachments` (multipart `file`) returns 200; the URL slug (`.../task/K65v4sfDnr` -> `/api/items/K65v4sfDnr/attachments`) is a 404. Under Git Bash curl also needs the `C:/...` path, `@/c/...` gives HTTP 000. `GET /api/v2/task/{id}` does not list attachments, so the upload response is the only read-back.
2. A search-result summary is not a status: before writing "deadline X" or "regeling open", open the primary source. Two of the six regeling facts changed meaning that way (RPO expired; SvdJ Accelerator's "applications open" text was last year's).
3. Sample covers embed the broadcaster's YouTube thumbnail: fine in a pitch to that broadcaster, not for public posting.

Related: [[debate-thermometer-print-report-3837-owner-pr-delivered-page-route-gaps-found-only-by-rendering-a-real-pdf]], [[debate-thermometer-insights-3836-owner-pr-delivered-code-but-live-backfill-crashed-llm-json-flake]], [[headless-markdown-to-pdf-reportlab-no-pandoc-2970]]
