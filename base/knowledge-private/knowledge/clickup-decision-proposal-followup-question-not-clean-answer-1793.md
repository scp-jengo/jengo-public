# Decision-proposal follow-up: human's reply is a clarifying question, not a letter answer (task 1793)

**Context:** Task 1793 is a root-cause ticket about a client site's Review/AggregateRating
JSON-LD being built from two insider quotes (the founder and a team member), which Google's
structured data guidelines treat as fake/manipulated review markup. A prior session already did the full investigation, opened
PR #11 on the site's theme repo (schema-disabling change, verified via
`php -l` + a standalone harness, NOT merged/deployed), and posted a proper decision-proposal
comment with an (a)/(b) choice. the owner replied — but not with a letter. He replied with a
clarifying/pushback question: whether the founder, who also uses the system, counts as a user
of the system. The task's status never moved off `backlog` (the orchestrator's own status
transition for a decision-proposal reply apparently didn't fire, or was never actuated), so it
re-entered the BACKLOG refinement queue looking like a fresh, unstarted task.

**This is a genuinely new branch, sibling to the five LIVE-STATUS GUARD branches already
documented in the BuildBacklogTaskPrompt** (stale re-queue / low-end collapse / intentional
re-scope / own-session race). All five of those assume the human's reply (or the comment
trail generally) either confirms, rejects, or re-scopes the original ask. This case is
different: the reply raises a **sub-question that reframes a factual premise** (who the founder
actually is relative to the business) without giving a clean go/no-go, and does so via a
question mark rather than a decision.

**What NOT to do:** don't silently re-run the original root-cause investigation from
scratch (it's already done and correct), and don't bounce with a second bare "still needs
your input" comment (that just repeats the same round-trip the owner already partially
answered). Both waste a cycle.

**What to do:** treat the question as answerable with existing domain/policy knowledge if it
genuinely is (here: Google's review-authenticity guidelines don't carve out an exception for
"owner who is also a genuine user" — the same rule that blocks a business owner from writing
their own Google Business Profile review applies regardless of personal usage). Answer the
question directly and confidently in a new comment, re-state the recommendation with named
options (A/B/C) and a pick, then re-route to `needs input` again — the underlying decision
(ship the already-prepared, already-verified PR, live-prod content) still requires the owner's
explicit go-ahead per the live-prod-judgment-call rule, so this is not a case for resolving
straight to `testing` unilaterally even though the technical fix is 100% ready.

**Reusable check before answering a reframing question like this:** verify the code-level
state hasn't silently changed since the last comment (re-checked PR #11's live state via
`gh pr view` — still `OPEN`, not merged; re-curled the live site — the insider Review/
AggregateRating JSON-LD is still being served) before trusting the prior session's "not
deployed" claim is still current.

**How to apply:** whenever a backlog-dispatch session's Phase 1 comment read shows the most
recent human comment is a QUESTION in response to a decision proposal (not a letter/decision),
don't default to either "re-refine from scratch" or "bounce with the same bare ask again" —
answer the question on its merits (using domain knowledge, not another round of investigation)
and represent the underlying original decision proposal again, updated for the new information,
before re-routing to `needs input`.

See also [[decision-needed-triage-resolve-not-bounce-2945]] (resolve rather than bounce when
the session has enough information) and the LIVE-STATUS GUARD branches in
`skills/clickup-refinement.md` for the sibling re-queue-race branches this one extends.
