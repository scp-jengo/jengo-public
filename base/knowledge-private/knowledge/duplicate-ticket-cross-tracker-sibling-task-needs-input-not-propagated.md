---
title: Cross-tracker sibling-duplicate — needs-input status not propagated to the other ticket
source: JengoWork task 424 (coachingplatform, "Echte RAG-embeddings voor de kennisbank")
type: pattern
date_integrated: 2026-08-16
tags: [clickup, jengowork, duplicate-ticket, todo-flow, needs-input, board-scan]
relevance_to_jengo: closes a gap in the TODO-dispatch duplicate-detection family (items 1-5e in
  BuildTodoTaskPrompt) that none of the existing ID/PR/worktree/git-log checks cover.
---

# Cross-tracker sibling-duplicate: needs-input status not propagated to the other ticket

## Core Claim

A task can be a near-duplicate of a DIFFERENT ID on the SAME board, already correctly diagnosed
and routed to `needs input`/`blocked` by a prior session — but only on the sibling ticket. The
task actually being dispatched right now can still show zero comments and `todo` status, because
the prior session's status-change and comment only touched the sibling it was reasoning about,
never the ticket it was dispatched on. Every existing duplicate-detection check (comment scan,
`gh pr list --search <id>`, topic-keyword PR search, `git worktree list` grep, `git log --grep`)
comes back clean in this case, because there is no PR and no worktree on EITHER side yet — the
duplication exists purely at the ticket-description level, not in code or git history.

## Key Concepts

- **Sibling ticket**: a second, independently-created ClickUp/JengoWork task describing
  essentially the same feature request, filed under a different ID, often with no formal
  `dependencies` link and no textual cross-reference in either task's own description.
- **One-sided routing**: a prior agent session reasoning from the sibling ticket's context
  correctly identifies the overlap and the need for a human decision, but only has (and only
  edits) the sibling task open — the other half of the duplicate pair never gets touched.
- **Board-level scan**: `GET /list/<listId>/task` returning the FULL, unfiltered task list for
  the list/board this task lives on — not filtered by ID, PR, or branch name at all, just by
  scanning task NAMES for shared distinctive nouns.

## Architecture / Mechanism

The existing TODO-dispatch duplicate family (BuildTodoTaskPrompt items 1 through 5e in
`jengo-agi/Services/AgentCoordinator.cs`) all anchor on some artifact tied to THIS task's own
identity: its ID appearing in a comment/PR/branch, or a commit message citing it by ID. None of
them anchor on the TASK TRACKER ITSELF as a search surface. When two tickets for the same feature
exist with no PR, no worktree, and no cross-reference, the only way to find the sibling is to
read the tracker's own task list and pattern-match on topic, the same way a human triaging a
backlog would.

Confirmed sequence on task 424:
1. Step 0's comment fetch on 424 returned `{"comments":[]}` — genuinely empty, not a stale-cache
   or rate-limit artifact.
2. No PR existed for 424 under any search variant (ID, topic keyword, `--state all`).
3. No worktree existed for the target repo matching 424 or any topic keyword.
4. Filesystem/code investigation (finding the actual target repo, reading the exact
   `KennisbankEndpoints.KennisbankTekst(..., maxTekens: 24_000)` cap the task description quoted
   verbatim) confirmed the target repo and that the required chunk model only exists on an open,
   `CONFLICTING` PR (#9, `feat/edino-demo-tenant`) — not on `main` yet.
5. Only listing the ENTIRE board (`GET /list/8/task`) surfaced task 390, whose title
   ("Kennisbank: chunk-embeddings en vector-retrieval per tenant... vervangt 24k-tekens
   promptlimiet") is a near-verbatim match, whose description contains the exact same PR #9
   dependency and the exact same 24k-char literal, and whose own comment thread already recorded:
   *"Overlappende taak gevonden: taak 424 (al todo) vraagt om vrijwel hetzelfde... Nodig van
   the owner: 390 sluiten als duplicaat van 424, of een concrete scope-splitsing... Tot die keuze
   gemaakt is, zet ik dit op needs input."*
6. Task 390 had already been moved to `needs input` — but 424 was still `todo`, because the
   prior session's context was 390, and it never opened/edited 424 at all.

## Implications for Jengo

- Item 5f now added to `AgentCoordinator.cs`'s `BuildTodoTaskPrompt`: when sources 1-5e all
  return empty and no worktree/PR exists on either side, list the whole board/list and
  topic-match task titles before assuming the work is genuinely untouched.
- When a prior-session diagnosis is found on a sibling ticket recommending a human decision
  (merge/split/close-as-duplicate) and the sibling is already at `needs input`/`blocked`, the
  correct action on the current ticket is to mirror that status (not re-implement, not leave at
  `todo`) — implementing here would risk exactly the colliding-implementation outcome the prior
  session was trying to prevent by asking for a human decision in the first place.
- This is a genuinely different failure mode from the existing 5d ("near-identical ID, feature
  already shipped under sibling task" — a MERGED-code case) and 4f ("different ID, active WIP
  worktree" — a git-visible case): here nothing has shipped and nothing is checked out anywhere;
  the only signal is tracker-level task-list text.

## Connections to Existing Knowledge

- Sibling pattern in the same duplicate-detection family: `5d` (near-identical ID, feature
  shipped under sibling task, git-history-detectable) and `4f` (different ID, active WIP
  worktree, git-worktree-detectable). This case (5f) is the git-invisible variant — pure
  tracker-text duplication with no code artifact on either side yet.
- `[[jengowork-testing-status-server-blocked-review-is-ceiling]]` — the general JengoWork
  status-gate model this routing respects (agent ceiling is `review`/`feedback`/`needs input`/
  `blocked`, never `testing`+).

## Actionable Takeaways

- On any from-scratch TODO dispatch where the description cites a suspiciously specific literal
  (an exact cap, an exact file/method name, a specific dependency branch) with no PR/worktree
  found anywhere: before implementing, pull the full board/list task listing and grep task names
  for the same distinctive nouns, not just the task's own ID.
- Treat a sibling ticket's existing "needs the owner's call" comment as authoritative — do not
  re-litigate the scope-split decision unilaterally, and do not implement past it.

## Update 2026-08-22 — "mirror the sibling's status" breaks once the sibling starts moving

Re-dispatched on 424 four days after the original diagnosis. Status was still `todo` (the prior
session's own "setting this to needs input" never actuated — a plain status PUT failure, not a
new finding). But the sibling (390) had moved on: the owner had replied on BOTH tickets with the
same directive in each direction ("wacht tot de andere taak af is, dan kijken we naar deze" /
"wacht tot die taak af is en dan kijken we of deze ook is afgerond") — circular phrasing, but
resolved in practice by a session picking 390 as the one to actually build, opening PR #16
(draft) there and writing "sibling task 424 covers the same request — will flag it resolved once
this PR merges" directly in the PR body.

This means the original doc's guidance to "mirror the sibling's status" (line 73: usually
`needs input`) is only correct for as long as the sibling itself stays at `needs input`. Once the
sibling starts active implementation, mirroring its exact status stops making sense — the
sibling's status will keep changing (todo → PR opened → review → testing) while the duplicate
ticket's own state should NOT track it 1:1. The correct status for the duplicate at that point is
`blocked` (upstream-dependency framing: this ticket cannot proceed until the sibling's PR merges,
matching the PROSE-DECLARED PREDECESSOR handling in BuildTodoTaskPrompt), with a comment citing
the sibling's PR number and a promise to resolve once it merges — not a repeat of whatever status
label the sibling happens to carry at each poll.

Also confirmed: a human resolving an ambiguous/circular "wait for the other one" comment thread
by acting on ONE of the two tickets (not both) is a valid, sufficient signal — the acting
session's own PR-body cross-reference ("will flag it resolved once this PR merges") is what
disambiguates which ticket is primary, not the wording of the owner's replies themselves.
