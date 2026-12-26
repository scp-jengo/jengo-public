---
name: a client-insights-bcc-emblem-stale-meeting-premise-3198
description: A meeting-filed task's problem statement can be stale within hours because a sibling PR already shipped part of it before or during the meeting - verify against git history, not just the transcript
metadata:
  type: project
---

Task 3198 ("BCC page: add the shield emblem") was filed from meeting CUMWVS
(2026-09-10, 21:26-22:21) with the problem stated as "the BCC page has no
emblem at all". That was already false for desktop by the time of the
meeting: task 1628 / PR #1359 (commit c45a621d, merged 2026-09-09 17:47,
the evening before) had already added `BCC_emblem.png` as a corner seal on
the BCC hero (`page-bcc.php` -> `sealImg` -> `BccPage.tsx`'s
`.bdb-cat-hero__seal`). The real, narrower gap: that same PR's own mobile
media query (`a client-dashboard.css:4140`, `@media (max-width: 768px)`)
explicitly hides the seal with `display: none` - almost certainly because
the fixed top/right absolute position collides with the stacked hero title
at that width, not a deliberate design choice to omit it on mobile. This
mobile-hidden state was already flagged as a sibling fact in a separate
task's refinement the same day (task 3199's insight: "sibling element
`.bdb-cat-hero__seal` ruled out because it is display:none on mobile").

**Why:** A task filed straight from a live meeting transcript captures what
attendees observed/remembered in that moment, not a verified current
codebase state - and the codebase can have moved in the hours immediately
before (or even during) the meeting. Copying the transcript's problem
statement verbatim into the refined description would have told the next
implementer to "add" something that already exists on desktop, risking a
redundant re-implementation or confusion when they find the desktop hero
already has a seal.

**How to apply:** For any meeting-filed or self-reported "X page is missing
Y" ticket on a client Insights, grep the codebase for the described element
first (class name, asset filename, i18n key) before trusting the problem
statement is still accurate - and if a hit is found, check `git log`/`git
blame` on the owning file for how recently it landed relative to the
ticket's own filed/meeting timestamp. If it's already there in some form,
rewrite the Problem section to say so explicitly and narrow the Solution/
Done-when to the actual remaining gap (here: mobile visibility, not
desktop addition) rather than silently keeping the original, now-inaccurate
framing. See [[a client-css-masked-specificity-oversize-local-swap-verify-1638]]
for the sibling pattern of a CSS rule masking what's actually rendered.
