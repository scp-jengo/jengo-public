---
title: Debate Thermometer 3843: multi-tenant + read API + embed widget, adopting a finished-but-unreported PR
source: JengoWork task 3843 (board 73), PR #15 <github-org>/debate-thermometer
type: discovery
date_integrated: 2026-09-24
tags: [debate-thermometer, multi-tenant, playwright, shadow-dom, adopt-and-verify, deploy-checklist]
relevance_to_jengo: second same-day case of a dead session leaving finished work that looks untouched; adds the cross-origin widget verification recipe and a deploy-list check
---

# Debate Thermometer 3843: adopt a finished PR, verify tenancy for real

Task 3843, PR #15 (base master, ready, mergeable, NOT deployed). 2026-09-24. Status moved to `review`, implementation_confidence 80.

## What was there
A session on 2026-09-23 had committed everything (tenant-scoped store behind `/t/<slug>/`, per-tenant hashed API and widget keys, read API `/api/v1`, `static/widget.js`, per-tenant usage metering, admin + tenant-settings UI, 88 tests), pushed, marked the PR ready and written its AGENT_PROGRESS entry. It then ended (activity log: `unassigned` at 18:49) without the ClickUp comment or status move. The task showed 1 comment ("Started") and `todo`, so it re-dispatched as fresh work.

## Lessons
1. **Detect the dead-session-after-finish state from three cheap reads, then verify instead of redo.** `GET /api/items/<id>/activity` (assigned/unassigned/moved timestamps), `git status` + `git log origin/master..HEAD` in the existing `-<taskId>` worktree, and `gh pr view` (isDraft false, mergeable). Clean worktree + pushed tip == PR tip + no running process = finished work, not a live sibling. Second occurrence in one day (3842 was the first), so treat "1 Started comment + todo + ready PR" as a known signature.
2. **Verify tenant isolation from the outside, not from the test suite.** The 88 tests pass, but the value was in running the real app on a copy of the live data and asserting each boundary with curl: anonymous and non-member both get identical 404/redirect on every `/t/<slug>/...` route (report, snapshot.html, print, settings, keys POST), the tenant copy of a video wins in `scope=all` and never appears in the public index, sitemap, llms.txt, `advies_maker` and `tag_labels` are stripped from the API, an API key in the query string is rejected, a widget key on the API and an API key on the widget both 403. Seed a private report by copying a public one and changing one visible value (temperature 11, label `TENANT-PRIVATE-COPY`): any leak is then a visible string, not a judgement call.
3. **Cross-origin widget check recipe.** Serve the demo page from a second port with `python -m http.server` (Start-Process, record PID), point it at the app port, drive with Playwright, and read the badge through the shadow root: `host.shadowRoot.querySelector('a').innerText` plus `.href`. Assert four cases: keyless public badge, keyed private badge (proves the tenant copy is served and the link goes to the login-gated `/t/` URL), unmeasured video renders nothing with zero console errors (server returns `200 {found:false}`, not 404), bogus key renders nothing (one 401 console line is expected, that is the browser logging the failed fetch). Screenshot the dark theme and look at it. Python `print` of `inner_text` needs `PYTHONIOENCODING=utf-8` on this host (cp1252 chokes on the arrow glyph); the screenshots are saved before the print, so a crash there is cosmetic.
4. **A PR body's deploy line can list only the NEW files.** PR #15 said "copy `api.py tenants.py usage.py static/ templates/`", but the diff also edits `app.py`, `storage.py` and `i18n/*.json`. Following it literally boots the old `app.py` without the tenant blueprint wiring. When finalizing any PR whose body carries deploy steps, derive the list from `git diff --stat origin/master...HEAD`, not from memory of what was "added". Fixed via `gh api -X PATCH repos/<o>/<r>/pulls/<n> --input body.json`.
5. **Scratch cleanup by PID, not image name.** Both scratch servers (app + demo origin) were started with `Start-Process -PassThru`, PIDs written to files, stopped with `Stop-Process -Id`; ports confirmed closed afterwards. Other sessions run python/node on this host.

## Open (owner decisions, stated in the ClickUp comment)
- Not deployed; IAM-role membership (`debat:tenant:<slug>`) needs the `role` claim fix from PR #5 live, registry members work now.
- A publishable widget key deliberately exposes temperature/label/winner of the videos it points at on the embedding page.
- Tenant watchlist is storage + filter + API only; joining it with monitoring follows (PR #19) is backlog task 4043.

## Connections
- `debate-thermometer-sources-3842-fetcher-interface-import-real-run-found-video-wording-and-crlf-edit-trap.md` (same adopt-and-verify pattern, same day; its open item "imports show on the public overview" is what per-tenant visibility here addresses)
- `debate-thermometer-monitoring-3838-scheduler-tick-through-the-service-real-run-found-base-path-and-json-flake.md` (follows vs tenant watchlist overlap, task 4043)
- `debate-thermometer-admin-advice-3800-idless-batch-delivered-iam-role-claim-name-mismatch.md` (the `role` vs `roles` claim that gates IAM tenant membership)
