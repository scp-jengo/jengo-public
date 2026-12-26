---
name: a client-predecessor-merge-silently-expands-scope-obsoletes-ask-3031
description: A hard-predecessor task's merged PR can silently expand beyond the scope named when it was cited as a blocker, making the dependent task's literal ask structurally inapplicable rather than just already-done
metadata:
  type: project
---

Task 3031 (a client Insights, "Remove dark overlay from images" on the search page) was
correctly flagged in its own refinement comment as blocked on task 3038 ("Align hero layout ...
across About, BCC, and a client Collection pages") as a hard predecessor, because 3038 was about
to replace the whole search-hero section. By the time 3038 merged (PR #1353), its own title had
grown to "Align hero layout ... across About, BCC, a client Collection, **Search**" - the scope
had silently expanded past what the blocking comment described, since nobody re-announced the
scope change back on 3031.

This is a different failure mode than [[jengo-live-meeting-per-meeting-board-classification]]-
style staleness or a plain "the fix already shipped" case (see the PREDECESSOR-NOW-MERGED
RE-DIAGNOSIS check already in the TODO prompt). Here the merge didn't just satisfy 3031's ask -
it restructured the DOM so the ask no longer parses: 3031 wanted "replace the box-shadow with a
vertical divider between the search panel and the photo," but 3038 moved the panel from
*beside* the photo to *below* it (a separate `.bi-search-hero__panel` block under a full-width
`.bdb-cat-hero` banner, reusing the same split-hero component now shared with About/BCC/
Collection). There is no longer a shared edge between panel and photo for a vertical divider to
sit on. Meanwhile the OTHER complaint in the same task (dark photo overlay from a masked fade
layer, `.bi-search-hero__bg`) was fully resolved as a side effect - that whole CSS layer no
longer exists, replaced by the same `.bdb-cat-hero__veil` gradient used sitewide.

**Why:** Treating "predecessor merged" as binary (blocked -> unblocked -> implement the original
plan) misses that a merge can move the target so far that the original plan is no longer a valid
instruction, not just an already-satisfied one. Implementing it literally (e.g. forcing some kind
of vertical border onto a now-stacked layout) would have produced a nonsensical result on a
just-shipped, reviewed, shared design component.

**How to apply:** When a predecessor task named as a hard blocker has since merged, don't just
confirm it merged and proceed - re-read the predecessor's actual PR title/diff for scope beyond
what the blocking comment described, and re-render the dependent task's own literal ask against
the CURRENT live markup (screenshot it) before writing any code. If the ask's own premise (an
adjacency, a specific element, a specific layout relationship) no longer holds, don't guess a
substitute - route to `needs input` explaining specifically what changed and ask what, if
anything, is still wanted. Don't silently no-op-close either: state plainly which parts of the
original complaint are already resolved (with evidence - screenshot, live HTML check, automated
click-through) so the human doesn't have to re-diagnose from scratch, and isolate only the
genuinely-open question.
