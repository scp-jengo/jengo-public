# Multi-repo task: a clean worktree on repo B doesn't mean repo B has no prior/competing work — still run the topic-keyword PR search per repo

## What happened
Task 869ejuycr ("WhatsApp bridge: automatic Whisper transcription + eager media decrypt")
spans two repos: `whatsapp-bridge` (does the actual transcription/decryption) and `jengo-agi`
(consumes the result). On `whatsapp-bridge`, a prior session had left a real, substantial,
~4-hour-old abandoned WIP in a task-ID-named worktree — found via the STRUCTURAL CROSS-CHECK
(`git worktree list` / directory scan), reviewed, completed, and shipped as PR #5.

On `jengo-agi`, the matching worktree (`jengo-agi-869ejuycr`) was completely clean — 0 diff,
just a few commits behind `develop`. That cleanliness was (implicitly) read as "nothing to
find here, implement fresh" and the session went straight to editing `WaMessage`/
`WhatsAppInboxMonitor.cs` without first running a topic-keyword PR search on `jengo-agi`
specifically (only `whatsapp-bridge` got that treatment, because that's where the WIP was).

Only the *mandatory, end-of-flow* PRE-FINALIZE DUPLICATE-DISPATCH RE-CHECK (`gh pr list
--state open` on jengo-agi, just before posting the closing ClickUp comment) surfaced **PR
#93** — "WhatsApp inbound handler: voice transcription + media files", open since
2026-08-18 (8 days stale), zero task-ID reference anywhere, built via a completely different
architecture (a push webhook + its own `WhisperService` needing a direct `OpenAI:ApiKey` on
jengo-agi) but solving the *literal same problem* this task describes. Its title shares real
topic words with this task's own title/description ("voice transcription", "media files") —
a `gh pr list --repo <github-org>/jengo-agi --state open --search "transcription"` at Step 0
would very likely have found it immediately, the same way the TOPIC-KEYWORD FALLBACK is
already supposed to work.

## The gap
The existing duplicate-detection protocol (comment scan, PR search by task ID, TOPIC-KEYWORD
FALLBACK, `git worktree list` structural cross-check) is written per-task, and in practice
gets executed against whichever repo the session's attention lands on first — usually
wherever a worktree/WIP is actually found. On a multi-repo task, an untouched/clean worktree
on the *other* repo reads as "confirmed nothing here" when it only proves "no local WIP was
left in this specific worktree" — it says nothing about whether an unrelated PR already
exists on that repo's remote, built independently (different branch name, no task ID, no
worktree at all — pushed straight from a different local clone or a since-deleted worktree).

This is a new variant of the existing duplicate-ticket family (see
[[duplicate-ticket-unrelated-id-topic-search-body-only-match]],
[[multi-repo-task-requires-filesystem-wide-worktree-fanout]]): those cover "the sibling exists
under a different ID/title, found via search or a filesystem-wide worktree scan." This one is
"the sibling exists on a *different repo* than the one carrying the obvious WIP, with no local
worktree trace at all, and only the routine end-of-flow duplicate-PR sweep caught it — because
that per-task check was never independently run per-repo at Step 0."

## How to apply
On any multi-repo task, run the topic-keyword `gh pr list --state open --search "<word>"`
sweep **on every repo the task touches**, not just the one where a WIP/worktree was found.
A clean worktree is evidence about *that worktree*, not about the repo's remote PR list —
don't let it substitute for the search. Do this at Step 0, before implementing, not only as
the end-of-flow PRE-FINALIZE re-check — catching it early avoids building a second
architecture for a problem someone already has an open (if stale) PR for, and gives the
option to route the finding into the implementation decision itself (e.g. reviewing the
existing PR's approach before choosing your own) rather than just flagging it after the fact.

## Outcome
No rework needed this time — the two PRs take genuinely different, non-overlapping approaches
(bridge-side ingest-time transcription + polling vs. jengo-agi-side webhook + direct Whisper
call) and don't conflict at the file level enough to block either from merging, though running
both live would double-handle the same messages. Left PR #93 untouched (not mine to close
unilaterally) and flagged the conflict explicitly in the ClickUp comment for the reviewer to
decide: close #93 as superseded, or reconcile the two mechanisms.
