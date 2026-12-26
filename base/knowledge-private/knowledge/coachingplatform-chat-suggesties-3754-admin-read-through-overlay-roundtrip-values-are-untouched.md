---
title: Coach OS 3754 - when a public read path overlays source B on source A, the admin read must go through the same overlay and round-tripped values must count as untouched
source: JengoWork task 3754 (Coach OS board 8), <github-org>/coachingplatform PR #110 (builds on PR #97 / task 4102)
type: pattern
date_integrated: 2026-10-09
tags: [coachingplatform, chat-suggesties, kennisbank, dual-config-conflict, admin-form-roundtrip, overlay, e2e-verification]
relevance_to_jengo: any admin form whose stored value is overridden at read time by another source (doc, env, tenant default) has three coupled bugs, and fixing only the visible one leaves two latent ones
---

# 3754: the read side of the chat-vragen conflict

## What happened

3754 was filed as a follow-up to the 3749 review ([[coachingplatform-chat-suggesties-kennisbank-override-3749]]): the Kennisbank doc `chat-vragen`
overrides `chat_suggestie_1..3` on every `GET /api/branding/{slug}`, so a saved admin value silently does nothing. By the time a TODO session
picked it up (refined 2026-10-02) sibling task 4102 / PR #97 had already merged and shipped (v1.1.17, 2026-09-29): saving the fields now updates an
EXISTING doc, and "Genereer suggesties" also writes the UI-text keys ([[coachingplatform-generate-chat-suggestions-saves-chat-vragen-doc-plus-stub-llm-e2e-recipe-3909]]).
The write side was done; 3754's acceptance criteria (visible active source, no save-succeeds-nothing-changes) were only half met. Reading
`git log`/`gh pr list --search "chat-vragen"` first (not the task text) found that in one call, and the remaining work was a narrow follow-up PR, not a re-implementation.

## The pattern: one overlay = three coupled bugs

When the PUBLIC read path applies "source B (doc) over source A (instellingen.json)":

1. **Writes ignored** - the visible one (fixed by PR #97 with write-through into the doc).
2. **Admin page shows stored A, not effective B** - after B changes elsewhere (coach edits the doc in Kennisbank) the fields are stale and nothing says why.
3. **Form round-trip** - the admin form re-sends EVERY field on each save:
   - if the form shows stored A values, a one-field edit writes the stale siblings through into B and overwrites the hand-edited doc lines;
   - if the form shows effective B values (the fix for 2), a naive merge copies B into A on every save and rewrites/reformats B (a hand-made doc with heading and bullets
     is normalised to bare lines) even for an unrelated save.

## Fix shape (PR #110)

- ONE pure overlay function (`MetChatVragenDoc`) used by the public read path, the admin GET and the write baseline - so "effective" cannot drift between them.
- Admin GET returns the effective values plus a source flag (`chatSuggestiesBron: "kennisbank" | "instellingen"`); the card shows one line saying which source is active.
- On PUT, a payload value equal to what the page displayed (effective, trimmed) is **untouched** and dropped before any merge; the write-through list is built from
  effective baseline + the real changes only; if that list equals the doc's parsed content the doc is not written at all.
- The UI-text merge + doc sync was extracted into `PasUiTekstenToe(db, d, payload, ct)` so the whole decision table is unit-testable with the InMemory provider (no web host
  in Coach.Tests). 12 new tests incl. "doc edited in Kennisbank, coach changes field 1, lines 2-3 survive" and "unrelated save leaves a hand-made doc byte-identical".

Deliberately NOT done: `chat_disclaimer` has the same shape (doc `disclaimer:` line wins over the admin field); the admin GET does not mirror it, so that conflict is unchanged.

## Verification recipe that worked (Coach OS, ~10 min)

- Data root = `Kennisbank__Pad=<scratch>/data/kennisbank/publiek` (data root is two levels up), `ASPNETCORE_URLS=http://localhost:5977`, run the built dll via PowerShell
  `Start-Process -PassThru` and keep the PID; stop only that PID.
- The built frontend bakes the deploy base path `/coaching/`: rebuild for the local check with `MSYS_NO_PATHCONV=1 YYS_BASE=/ npx vite build`
  ([[coachingplatform-vite-base-path-blocks-local-playwright-verification]]; without MSYS_NO_PATHCONV Git Bash turns `/` into `/Program Files/Git/`).
  `backend/Coach.Api/wwwroot` (index.html + hashed assets) is TRACKED: afterwards `git checkout -- backend/Coach.Api/wwwroot` and delete the new untracked asset files, never `git add -A`.
- Default tenant `manon`, seeded demo coach login, login button text "Log in", the card is under the "Instellingen" tab, save button "Alles opslaan".
  Seed the doc straight into `tenants/manon/coach.db` (`KennisDocumenten`) with python sqlite3; save values via `PUT /api/instellingen/teksten`.
- Evidence file for the JengoWork evidence gate: `POST /api/items/<taskId>/attachments` (multipart `file=`) with the Playwright screenshot.

## How to apply

Before touching any "admin field vs. override source" ticket: (1) `gh pr list --state all --search <topic>` for a sibling that already shipped the write side; (2) check all three bugs above,
not just the visible one; (3) test the round-trip (unrelated save, one-field save, source edited elsewhere) - those are the cases a happy-path "edit and look at the public site" run misses.
Related: [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (hit again finishing this task).
