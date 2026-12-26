---
title: A dashboard/UI rewrite can silently drop a shipped selector while the backend keeps full support — grep git history of the file, not just the feature name
source: task 869ct2h4j (jengo-agi, Hybrid Agent Mode dashboard), 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [regression-diagnosis, git-archaeology, ui-rewrite, testing-failed-loop, jengo-agi]
relevance_to_jengo: jengo-agi's own dashboard (wwwroot/index.html) has been rewritten wholesale at least twice (static HTML → "complete UI overhaul" Vue 3 rewrite, commit 1cdaa93) since Hybrid Agent Mode first shipped. Every future dashboard-touching task risks the same class of regression, and jengo-agi is also the harness that dispatches every other TODO/review task — a fast, reliable diagnosis technique here compounds.
---

# UI rewrite drops a feature the backend still fully supports

## Core Claims
1. A big "complete UI overhaul" commit can silently drop a specific control (a dropdown, a
   button, a whole card) that a much earlier, narrower feature PR added — with zero test
   coverage catching it, because nothing asserts "this select still exists" across a full
   framework rewrite (static HTML → Vue 3, in this case).
2. The backend can keep 100% of the plumbing for the dropped feature (property, GET/POST
   endpoint, persisted config field) working correctly the whole time. `grep`-ing the backend
   alone for the feature name finds it and wrongly suggests "already implemented, nothing to
   do" — the gap is UI-only and invisible to a backend-only search.
3. `git log --all -p -- <the one file>` combined with `grep -i "<distinctive UI label>"` on
   that diff stream is the fastest way to find WHEN and WHY a control disappeared — much
   faster than diffing two full-file versions by eye, especially in a 2000+ line single-file
   Vue app with no component boundaries.
4. Once the origin commit is found, check whether the label used to be an actual FEATURE and
   not just a naming/rename artifact — grep the commit message + surrounding diff to see if
   it was truly removed (not merely renamed) before writing a restoration fix.

## Key Concepts
- **Feature-complete backend, UI-incomplete frontend**: the two halves of a feature can drift
  independently across a rewrite. Verifying "is this implemented" requires checking BOTH
  halves separately, not just one search that happens to succeed.
- **git log -p -- <path> | grep**: treats the file's entire history as one greppable text
  stream. Much cheaper than manually diffing N historical revisions, and immune to the file
  having been fully rewritten (rename-detection isn't needed — you're grepping diff content,
  not tracking a moved block).

## Architecture / Mechanism
For task 869ct2h4j: the original commit (`0ee49dd`, 2026-04-05) added CLI/API execution-mode
dropdown. A same-day follow-up (`2722d1c`) added a dedicated "OpenAI API Model" selector
(GPT-4o/GPT-4/GPT-4o-mini radios) shown only in API mode. Three months later, `1cdaa93`
("complete UI overhaul") rewrote the whole dashboard to Vue 3 — the OpenAI model selector
never made it into the rewrite, while `AgentCoordinator.ApiModel` + `GET`/`POST
/api/configuration` kept round-tripping the field the whole time, invisibly. The task's own
`testing failed` comment ("the openai option is completely gone") was the only external signal;
nothing internal (build, tests) could have caught it since there was no test asserting the
selector's existence.

## Implications for Jengo
- When a `testing failed` comment reports "X is gone" on a feature whose backend still greps
  clean, suspect a UI-rewrite regression before suspecting the report is wrong or stale.
- Diagnosis recipe: `git log --oneline --all -- <the one rendering file>`, then `git log --all
  -p -- <path> | grep -n -i "<label from the bug report>"` to find every historical mention,
  then bisect by commit date around when the file was "overhauled"/"rewritten".
- Fix is almost always frontend-only and low-risk: re-add the missing control bound to the
  SAME config field the backend already exposes — no backend change, no migration, minimal
  diff, easy to verify (extract the inline script, `node --check` it; mount just the edited
  template fragment in a standalone Playwright harness with a mocked `cfg` ref to prove the
  conditional rendering and event bindings work, without needing the full page's auth/OIDC
  stack).

## Connections to Existing Knowledge
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — same instinct
  (don't boot a second live orchestrator / don't require full OIDC login) applied here to a
  pure frontend template fix: mount just the edited Vue fragment standalone instead.
- [[duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task]] — the sibling task
  869ct2h3m diagnosis that first surfaced this exact rewrite (`1cdaa93`) dropping a DIFFERENT
  piece of the same original feature (the chat-window UI, fixed by PR #26/commit 8a33784).
  Two independent regressions from the same rewrite commit, found by two different sessions
  months apart — a UI rewrite is a genuine one-to-many regression risk, worth treating as a
  standing suspect whenever a `testing failed` report says a control "used to be there".

## Actionable Takeaways
- Before implementing a "testing failed: X is gone" task from scratch, run the file's own git
  history grep BEFORE assuming re-implementation from zero is needed — the fastest fix is
  usually "restore + rewire to the existing backend field", not "build X".
- When a big rewrite/overhaul commit lands on a control-dense dashboard file, treat it as a
  standing regression-debt item: any prior narrowly-scoped feature PR touching that same file
  is a candidate for "silently dropped", worth a quick post-rewrite audit rather than waiting
  for a user bug report per lost feature.
