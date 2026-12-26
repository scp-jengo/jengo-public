---
title: Watchdog on a pure data-entry ClickUp task — concurrent writes are invisible to both git checks and ClickUp
source: watchdog-869emucfk (a client Insights, category/type translation data entry, 2026-08-20)
type: pattern
date_integrated: 2026-08-20
tags: [watchdog, clickup, data-entry, concurrent-session, i18n, verification]
relevance_to_jengo: The watchdog playbook's concurrent-session detection (STEP 1.6/1.6a/1.6b) is entirely git/worktree/PR-shaped. A ticket whose "work" is direct API writes against a live backend (no repo, no branch, no PR) has zero footprint in any of those checks — a concurrent session can complete 100+ real writes with no trace anywhere the watchdog knows to look, until the watchdog independently re-queries the same live state twice and diffs it.
---

# Watchdog on a pure data-entry ClickUp task — concurrent writes are invisible to both git checks and ClickUp

## Core Claims

1. Some ClickUp tickets are pure data-entry (translate N records via `POST /api/.../import`, no code change) — the task's own description says so explicitly ("this is a content/data-entry job, not a code change"). These have no git worktree, no branch, no PR, ever.
2. The watchdog playbook's entire concurrent-session detection apparatus (STEP 1.6, 1.6a, 1.6b) keys off git state (`git status --short`, file mtimes, `gh pr list`) — none of it applies to a task whose "work product" is rows written directly to a live database via authenticated API calls.
3. On this task, a concurrent session (never identified — no ClickUp comment, no status change, no visible trace anywhere) completed a large batch of real translation-import API calls in the ~3 minutes between two of my own read-only verification queries against the same live endpoint. The only way I detected it was because I happened to re-query the exact same live state twice, minutes apart, for an unrelated reason (re-verifying a description precedent) and diffed the two snapshots.
4. Had I not re-queried, I would have proceeded on stale information — either duplicating the just-completed work, or (worse) concluding the task needed a large description rewrite / scope-narrowing when in fact it was already almost done.

## Key Concepts

- **Footprint-free concurrency**: work that leaves no trace in any system the watchdog is instructed to check (no git commit, no PR, no ClickUp comment) but IS real and IS live. The existing playbook only defends against footprint-free concurrency in git-tracked repos.
- **Before/after live-state diffing**: querying the same read endpoint twice, separated by unrelated work, and diffing the two responses is a cheap, general-purpose way to detect this — it doesn't require knowing a concurrent session exists in advance.

## Architecture / Mechanism

For a pure data-entry ticket (translation import, content migration, config push — anything where the "work" is API/DB writes with no repo involved):
1. There is no worktree to check for uncommitted changes (STEP 1.6 no-ops).
2. There is no PR to check for an open/merged state (STEP 1.6a no-ops).
3. `git status`/file-mtime liveness signals (STEP 1.6b) don't exist because there's no filesystem work at all.
4. The only liveness signal available is the live system's OWN state, sampled twice with a time gap.

In this occurrence: my first sweep (via the backend translation API) found ~11 remaining untranslated type names (mix of legitimate loanwords and genuine gaps). I made one narrow, verified fix (AR/Brouillard) via the API. Roughly three minutes later, re-querying the SAME endpoint for an unrelated cross-check showed all 11 gaps — including several I had not touched (Divo, Centodieci, W16 Mistral, Bolide, Tourbillon in ZH) — now resolved. ClickUp's comment count and status were unchanged across this entire window (checked immediately before and after). This can only mean a second, entirely invisible process was writing to the same backend concurrently.

## Implications for Jengo

- On any ticket whose "Technical notes" describe a write path with no repo/branch/PR involved (a bulk-import endpoint, a CMS content push, a direct SQL/API data job), do NOT treat "no worktree, no PR, clean git" as evidence the field is idle. Re-query the live system's own state at the START and again immediately before concluding/posting — a diff between those two reads IS the concurrency signal, in the same way file mtimes are for git-tracked work.
- This generalizes the existing STEP 1.6b principle ("liveness is not a one-time gate cleared at session start") to non-git tasks: for ANY task type, the very last thing to do before posting a comment or changing status is to re-observe the actual target system's current state, not just re-fetch ClickUp comments (STEP 4.5 already mandates the ClickUp re-fetch; it does not mandate re-observing the underlying system of record, which is the gap here).
- When completing partial i18n/data-entry work, before inventing a new translation for an ambiguous case (a proper noun, a code, a brand name), mine the SAME dataset's own already-translated sibling fields first: (a) does this entity's own Description (already translated) contain a transliterated form of the Name? (b) do 3-of-4 batch-siblings already have the Name field done, leaving one as an outlier? Both were true here (AR/Brouillard's own description already used بروويار; its 3 siblings from the same apparent batch already had Name done) — this let the fix be a byte-for-byte reuse of already-vetted human/LLM-produced text rather than a freshly fabricated (and unverifiable-by-me) transliteration for a Chinese/Arabic proper noun.
- A QA reviewer's "still shows the English name" heuristic can false-flag entries that are correctly untranslated by design (alphanumeric model codes like EB218, EB110, EB112 — confirmed via cross-referencing 3 other EB-prefixed types that nobody flagged) alongside entries that are genuinely incomplete. Before fixing a reviewer-flagged i18n gap, classify each flagged item against the established convention actually present in the rest of the dataset, not against a uniform "must differ from English" rule.

## Connections to Existing Knowledge

- Extends `watchdog-live-concurrent-session-detection-before-worktree-edit.md` (STEP 1.6b) to non-git task types.
- Extends `watchdog-step-4-5-guard-defeated-by-unsorted-last-comment-869ekcbwf.md` — that doc covers re-checking ClickUp comments before posting; this doc covers re-checking the underlying system of record, which is a distinct blind spot even when the ClickUp re-fetch is done correctly.
- Related to `a client-multilingual-qa-869ek350k-review-3-bugs-filed.md` and the i18n review cluster — reviewers flagging "still English" without checking established loanword/code conventions is a recurring theme in this repo's translation work.
- Directly explains the concurrent write observed here: `translation-completeness-value-equality-false-positive-869emrckx.md` (written the same session, uncommitted at time of writing, by the parent-ticket 869emrckx session) documents that same-as-EN value equality is a false-positive detector for "untranslated," and that the authoritative check is the per-entity `GET /translations/{entityType}/{entityId}` row endpoint. That session evidently used the authoritative check to find and fill the true remaining gap (a small handful of genuinely-missing rows out of 630 entity/language pairs) via direct API writes — exactly the writes this doc's watchdog session detected mid-flight with zero ClickUp trace.

## Actionable Takeaways

- For any ClickUp task whose scope is direct-API/DB data entry (no repo): re-query the live system of record at session start AND immediately before posting/status-change, and diff. Treat any unexplained change as a live concurrent session, exactly as STEP 1.6b treats a changing git diff.
- Before fabricating a proper-noun translation, check the SAME entity's other already-translated fields and its batch-siblings for a pre-existing, already-vetted form to reuse.
- Don't let a reviewer's blanket "X is still in English" finding stand unexamined — cross-check against the dataset's own established conventions (alphanumeric codes, genuine loanwords) before treating every named item as a defect.
