---
name: refinement-unmerged-duplicate-branch-via-branch-name-grep-3304
description: Before drafting a fresh refinement spec, grep git branch names for the topic keyword, not just AGENT_PROGRESS.md prose - catches an in-flight, unmerged, partially-overlapping duplicate that a changelog-text grep can miss, and needs a predecessor-gate + scope-narrow disposition (not close-as-duplicate, not independent rebuild)
metadata:
  type: project
---

Task 3304 (JengoMail, "show Inbox+Sent as one thread with a reply-status
indicator") looked like a fresh feature request with no migration footer, no
bulk-import marker, and no title/body overlap with any other open ticket. A
`git branch -a | grep -i thread` on the target repo (cheap, ~1 command, run
before delegating any Explore agent) turned up
`origin/feature/1456-threading-conversation-view` - an unmerged branch
implementing ~900 lines of Message-ID/In-Reply-To/References threading,
`ConversationView.tsx`, and AI thread summaries, opened as PR #20 and already
sitting at "changes requested" (a real, verified reconciliation gap: replies
to pre-existing threads never join their old messages).

**Why the existing changelog-grep check (`knowledge/refinement-check-recent-agent_progress-for-just-shipped-duplicate-1007.md`)
alone isn't enough here:** that check assumes the duplicate is either fully
shipped (skip refinement) or not found. This case is a third shape - genuinely
in-flight, unmerged, blocked on its own review feedback, and only PARTIALLY
overlapping the new ticket's scope. `AGENT_PROGRESS.md` did contain an entry
for it, but a prose changelog can phrase the same feature differently than
the new ticket's own wording ("conversatieweergave" vs "threading" vs
"Inbox + Sent als een thread"); the branch name itself
(`feature/<ticket-id>-<slug>`) is a more reliable, convention-guaranteed
keyword surface than free-text prose, and it's a single grep with zero
ambiguity about what repo state it reflects (a live ref, not a point-in-time
changelog snippet that can itself be stale).

**Disposition used:** neither "close 3304 as a duplicate" (the underlying
work isn't shipped/live - 1456 is still `todo` with a code-level task on it)
nor "ignore the overlap and draft an independent spec" (would hand a future
implementer a ticket that reinvents `ThreadKey` computation from scratch and
guarantees a merge conflict with 1456's branch). Instead: named 1456 (plus
its PR #20 reconciliation fix) as a HARD PREDECESSOR in Technical notes and
as the first Done-when checkbox, and narrowed 3304's own Done-when to the
concrete slice 1456 does NOT cover even on its own branch - confirmed via
`git diff` that its `MailController.cs` thread endpoints still filter to a
single folder, so cross-folder (Inbox+Sent) merging, the "replied" indicator,
and per-conversation unread counting are all genuinely new scope. Stayed
`refined`, not `needs input` - this is a predecessor chain, not an open
decision (see `[[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]]`).

**Reusable step:** add "grep branch names for the ticket's topic keyword(s)"
as a companion to the AGENT_PROGRESS.md grep in the Recent-shipped-duplicate
check (Phase 2), not a replacement - run both, since either can catch what
the other misses.
