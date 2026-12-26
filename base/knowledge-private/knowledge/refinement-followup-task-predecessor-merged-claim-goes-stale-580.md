---
name: refinement-followup-task-predecessor-merged-claim-goes-stale-580
description: A self-filed follow-up task's own description asserted its predecessor PR was "merged" — verify live, it can still be open with failing CI by the time refinement happens
metadata:
  type: project
---

Task 580 (SEO God, BYOK content-optimization follow-up) was filed by a prior Jengo session as a
follow-up to task 565, with its own description opening "Follow-up to task 565 (BYOK OpenAI key
support, PR #681, merged)." At refinement time (2026-08-22), `gh pr view 681` showed the PR was
still **OPEN**, with CI failing across the board (Backend Tests, static-analysis, responsive/
network tests all FAILURE) — not merged at all.

**Why this happens:** a follow-up task is often filed in the same session as the predecessor's
own review, written with the expectation that the predecessor is about to merge (or already has,
by the reviewer's own action) — but "I reviewed and it looked mergeable" is not the same fact as
"it merged," and CI can fail after review approval, or the merge can simply not have happened
yet by the time a different session later picks up the follow-up.

**Why it matters for refinement:** task 580's entire scope (threading `userId` into
`CallGPT4oAsync`, extending `TokenValidationMiddleware.ByokEligibleActionTypes`) is built directly
on code that only exists on the predecessor's unmerged branch (`feature/565-byok-openai-key`).
Treating the "merged" claim in the description as fact — rather than re-verifying it — would ship
a refined spec whose implementation instructions don't even apply to `develop` yet.

**How to apply:** whenever a task description (yours or someone else's) states another task's PR
"is merged," don't trust the prose — re-verify with `gh pr view <N> --json state,mergeCommit` (and
`git merge-base --is-ancestor <sha> origin/<default_branch>` for the paranoid check) before using
that claim to scope work. If genuinely still open, this is a textbook HARD PREDECESSOR case per
the refinement skill's own guidance (name the task+PR explicitly as the first Done-when checkbox,
state testing is blocked until it lands, still move to `refined` — don't escalate to `needs
input` just because a predecessor hasn't merged).

Related: [[refinement-verify-technical-claims-against-origin-not-stale-local-checkout]],
[[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]].
