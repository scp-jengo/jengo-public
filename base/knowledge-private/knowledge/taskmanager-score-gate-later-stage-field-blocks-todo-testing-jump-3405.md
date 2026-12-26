# TaskManager score-gate: a missing later-stage field is not a `needs input` case

Task 3405 (taskmanager, "Reconcile 13 unmerged branches ahead of develop") is a branch-audit
task with no code fix needed: a prior session verified all 13 named branches (plus 12 more
found in a re-scan, 25 total) were already merged or superseded, deleted them from GitHub,
and documented the decision for each in one consolidated comment. That work was correct and
complete — independently re-verified this session via `gh api repos/<github-org>/taskmanager/branches`
(none of the 25 names remain) and by spot-checking 16 of the cited PRs directly (every
merged/closed claim matched exactly).

The problem was purely a status-routing bug. Per the PR-ALREADY-MERGED SHORT-CIRCUIT's
"if nothing remains, reconcile to `testing`" guidance, the prior session tried to PUT
`status=testing` directly from a TODO dispatch. The TaskManager score gate 422'd because
`review_confidence` was null — but `review_confidence` is the REVIEW stage's own field, never
the TODO stage's to set (see the IDEMPOTENCY rule in the TODO/REVIEW prompts: never overwrite
or fabricate a score field that belongs to another stage). The session correctly declined to
fabricate it, posted a `[SCORE GATE]` comment explaining the block, and then... stopped. Status
was left wherever it had been (effectively `todo`), with no further action. The task sat that
way until the owner manually noticed and commented "handle what is remaining and then review" —
a human had to intervene to unstick a transition that had no real blocker at all.

**The fix**: a missing score field that belongs to a *later* pipeline stage than the one you're
running (e.g. `review_confidence`/`test_confidence` blocking a jump to `testing`/`done` from a
TODO or merged-PR-reconciliation dispatch) is not a human-input blocker — it just means the next
stage hasn't run yet, which is completely normal. The correct routing is to fall back to the
nearest status your own stage IS authorized to complete (here: `review`, since the TODO stage
already owns/can set `implementation_confidence`), not `needs input`. `needs input` should be
reserved for a field that's genuinely yours to supply this transition and you can't honestly do
so, or a stage that has no next dispatch to ever fill it.

Fixed in `BuildScoreGate422Note` (`jengo-agi/Services/AgentCoordinator.cs`, shared across every
JengoWork-aware dispatch prompt) — commit 8cac00f on develop, 2026-09-15. The 422-handling
contract now explicitly names this later-stage-field case and routes it to falling back one
status rather than to `needs input`.

See also [[taskmanager-score-gate-masks-item-create-failure-as-404-3397]] for a different
score-gate failure mode (masking an unrelated 404) on the same system.

**Confirmed working, 2026-09-17**: task 3405 itself had bounced back to `todo` again (a
session between the fix landing and this one apparently reset it, per its own "Moving to
todo" comment on 2026-09-16). This TODO dispatch re-verified the prior reconciliation
independently (all 25 branch names still absent from GitHub, 15 spot-checked PRs all
matched their claimed merged/closed state), set `implementation_confidence=97`, and PUT
`status=review` directly — no 422, no bounce. The fallback-to-`review` fix in
`BuildScoreGate422Note` works as designed; the task just needed one session to actually
follow it instead of retrying `testing`.
