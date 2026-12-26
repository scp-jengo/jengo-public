# Review of a PR that sat while siblings merged: three gaps that exist only in the combination (task 3840, debate-thermometer PR #18)

**Date:** 2026-09-24. **Repo:** <github-org>/debate-thermometer (trunk-only, master). **Verdict:** approved after fixing on the branch, squash-merged (dd1c068), task to `testing`.

## Situation
PR #18 (ensemble measurements, `/methodologie`, machine/reviewed status) was reviewed and green on its own (105 tests), but master had gained #15 (per-tenant stores + public API + widget), #16 (fetcher interface, `analyze_source`) and #20 (monthly index) while it waited: CONFLICTING, 19 hunks. Every hunk was wiring (`runs` next to `tenant`/`data`), but merging is what made three real defects visible. None was in the PR's diff or in master alone.

## The three defects (each found by asking "what surface did the OTHER PR add that shows this PR's new data?")
1. **Deny-list serializer leaks a newly added sensitive field.** `api.py` `GET /api/v1/reports/<id>` returns the raw report minus `PRIVATE_REPORT_KEYS = ("advies_maker", "tag_labels")`. The PR added `review.reviewedBy` = the admin's e-mail. Every API key could read it, while the PR's own tests only checked the HTML page. Fix: allow-list the `review` block (`status, engine, reviewedAt, sourceHash`). Live probe = one API call with a tenant key; write the failing test first.
   - General rule: whenever a PR adds a field holding PII/secret to a stored record, grep the whole repo for every serializer that emits the record (`jsonify(rep`, `"report": body`, exports, feeds) and check whether it is an allow-list or a deny-list. A deny-list silently includes every new key. Same family as task 3920 (raw entity returned by a gated endpoint).
2. **Route that only knew the old store.** The review button's JS builds `BASE + '/report/<id>/review'`; in a workspace `BASE` is `/t/<slug>`, a path that did not exist (404), and the public route would have read the public store (same video id can exist in both). Fix: add the `/t/<tenant>/...` decorator pair (`defaults={"tenant": None}`), read/write with `scope = _tenant_scope()`, filter the running-job check by tenant, validate the id with `storage.valid_video_id`.
3. **Derived state not wired to every display surface.** "Undecided" (ensemble runs disagree) was rendered in the report body and print, but the meta/OG description, JSON-LD and the widget/API `winner` still named the representative run's winner. The tell was an **unused i18n key**: `ensemble.og_undecided` was in the catalog and referenced nowhere. When a PR adds a catalog key, grep for its use; a dead key marks a surface the author meant to wire and forgot. Also grep the field name (`winnaar`) across templates, JSON-LD builders, API/widget and sibling aggregators (found `monthly_index.py` as a follow-up).

## Method that worked
- Review the PR on its own merits first (abort the trial merge), then resolve conflicts hunk by hunk with a script that edits LF text and writes CRLF back (the worktrees are CRLF via autocrlf; multi-line Edit matches 0 times). i18n JSON: three-way merge at key level (base/ours/theirs), first check that `json.dumps(indent=2, ensure_ascii=False)` round-trips the file byte-for-byte.
- Positional-argument drift: the PR's tests called `_run_job(..., 3)` where `3` was `runs`; after the merge that slot is `tenant` ("invalid tenant slug: 3"). Put the new parameter last and pass it by keyword.
- Mutation-check every new test (revert the fix, watch it fail). One of my mutations silently did not apply (CRLF vs LF in the match string) and printed "OK": always assert the replacement count.
- Real evidence: scratch data dir (copy of live), fake login, second port, real Claude 3-run ensemble + comments-only re-measure, Playwright; stop the server by recorded PID.

## Verification numbers
277/277 tests on the merged tree (16 new); real ensemble comments 90/90/88 = 90 +/-1 (decided 2 of 3, matcher grouped two "nobody" wordings), conversation 82/82/82; re-measure kept the conversation stats and date.

Links: [[scoped-api-key-blast-radius-audit-secrets-in-entity-responses-key-minting-3920]] (raw entity returned by an API), [[debate-thermometer-ensemble-3840-real-runs-found-dissent-bug-and-first-neutrality-alert-left-8-of-8]] (implementation session of this PR), [[debate-thermometer-multitenant-3843-adopt-finished-pr-verify-isolation-shadow-widget-cross-origin-deploy-list-gap]] (the workspace/API PR it merged with). Pre-existing, not touched: `Â·` mojibake in `report.og_description` on master (i18n).
