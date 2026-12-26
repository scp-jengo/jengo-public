---
title: Review routing when a merged feature is deliberately dev-gated pending business sign-off
source: task 869eaxbyn (a client Insights, 3D Parts assembly view), PR #729 + PR #929 + PR #840
type: pattern
date_integrated: 2026-08-13
tags: [code-review, clickup-status-routing, feature-flag, a client-platform]
relevance_to_jengo: fills a gap in the a client-platform review protocol's growing checklist of "verdict routing" checks — none of the existing ~41 checks cover a feature that is fully built, tested, and merged, but deliberately unreachable in the deployed build pending a human business decision.
---

# Review routing when a merged feature is deliberately dev-gated pending business sign-off

## Core Claims

1. A feature can be 100% code-complete, fully tested, and merged to `develop`, and still not be ready to move a ClickUp task to `testing` — because a SEPARATE, already-merged PR intentionally hides it from every deployed build (`import.meta.env.DEV`-style gate) pending a human business decision unrelated to code quality.
2. This is a distinct case from every existing "gate" check in the a client-platform review protocol:
   - **PRE-MERGE DESIGN-CONFIRMATION GATE CHECK** only applies while the PR is still *open* — it tells you not to merge yet. Here, the merge already happened (deliberately, correctly, with its own dev-gate as the mitigation).
   - **ORTHOGONAL-DEFERRED-DECISION CHECK** assumes the deferred decision does **not** affect whether the merged code is reachable/testable — you merge and flag it as a follow-up. Here the deferred decision (business/brand-rights sign-off) is the *entire reason* the code is unreachable in the build testers will look at.
   - **HUMAN-GATED-TAIL** is for an irreversible *operational* action remaining (credential rotation, prod deploy) after the code ships live. Here nothing has shipped live at all — the code is deliberately inert in every non-dev build.
3. Moving such a task to `testing` is actively harmful: the task's own "How to test on the live site" instructions (written by a human tester before the gate existed) will send a human to a URL where the feature genuinely does not exist in the DOM — a guaranteed false "it's broken/missing" report, wasting a QA cycle on a non-bug.

## Key Concepts

- **Dev-only gate via build-time constant**: `const Panel = import.meta.env.DEV ? React.lazy(() => import('./Panel')) : null;` plus a `{Panel && (...)}` render guard. Vite's dead-code elimination means the whole lazy chunk is never even emitted in a `npm run build` production bundle — not just hidden by CSS/role, but structurally absent (confirmed via `ls dist/assets/` showing zero `three`/`Parts3D`-named chunks).
- **The gate can independently survive a later bug-fix PR**: PR #840 (fixing unrelated button-click and dialog-styling bugs inside the gated component) never touched the file holding the `import.meta.env.DEV` ternary — so merging it doesn't reopen the gate. Always verify this explicitly (re-grep the gating file's current content on the post-merge HEAD) rather than assuming a later PR in the same feature area left the gate alone.

## Key Relations

- Business/brand-rights sign-off pending → dev-gate merged as the correct interim mitigation → code-complete but deploy-unreachable → task cannot honestly move to `testing` → correct ClickUp status is `needs input`, not `review`-stuck-forever and not `testing`.
- A later, code-quality-only PR merging into the same feature area does NOT by itself reopen the gate — check the gating file specifically, don't infer from "another PR merged into this area."

## Architecture / Mechanism

Sequence observed on task 869eaxbyn:
1. PR #729 (2026-07-29): full feature merged, independently verified (build clean, 12+12 tests, DEV-gate not yet needed).
2. Human QA (a team member) finds a real bug (buttons unclickable due to a CSS overflow issue) live-testing PR #729's build.
3. Separately, the owner flags in a meeting that the whole feature must not be reachable on deployed test/prod until the client signs off on the interaction pattern + 3D-asset brand rights. PR #929 (2026-08-11) ships the `import.meta.env.DEV` gate same-day, verified via `npm run build` showing zero 3D-related chunks.
4. PR #840 (drafted 2026-08-05, merged 2026-08-13) fixes the button-click bug + adds a themed `ConfirmDialog` — touches only component files, never `TypeEdit.jsx` (the gating file).
5. Reviewing session (this one): rebuilt develop HEAD in a scratch worktree, confirmed `dist/assets/` still has zero 3D chunks post-#840-merge, ran the full frontend suite (844/844 pass, single-worker), and only then decided the ClickUp status.

## Implications for Jengo

- When reviewing a merged PR inside a feature area, always check whether a **sibling PR gates the whole feature** before deciding `testing` is the right status — grep the task's comment history for "gate", "hide", a named approver, "until X signs off", "brand rights", etc., and independently re-verify the gate is still in effect on the current HEAD (don't trust the gate PR's own age as proof it wasn't quietly reverted).
- The correct verdict language: code review can still be APPROVED/merged-and-verified on its own technical merits; the ClickUp status transition is a *separate* judgment gated by deploy-reachability, not by code quality. Post one comment naming both: the code verification evidence AND the specific human decision the task is actually waiting on, then set status to `needs input`.
- This is a new addition to the growing a client-platform "verdict routing" checklist (PRE-MERGE DESIGN-CONFIRMATION GATE, ORTHOGONAL-DEFERRED-DECISION, HUMAN-GATED-TAIL, DOD-ASSERTS-PRE-EXISTING-PROTECTION, etc.) — same family, distinct trigger condition (post-merge + deploy-gated + business decision, not code decision).

## Connections to Existing Knowledge

- Sibling checks in the same review-protocol family: `review-pr-complete-blocked-on-premerge-design-confirmation` (869e55zmn), `review-orthogonal-deferred-decision-not-a-merge-gate` (869e658fu), the HUMAN-GATED-TAIL carve-out (task 869dt64gp lineage).
- Verification technique reused: `tsc-noemit-root-project-references-silent-noop` family — same discipline of "don't trust a claimed clean build/gate, re-run it on the actual current HEAD in a scratch worktree."

## Actionable Takeaways

- Before setting `testing` on any review task, ask: "if a human opens the task's own How-to-test URL right now, will the feature actually be there?" If a dev-only/feature-flag gate makes the answer no, `needs input` is correct even though the code itself is done, tested, and merged.
- When verifying "the gate is intact," always re-derive it from the current build output (`npm run build` + inspect `dist/assets/`), not from re-reading the gating PR's own claims — a later merge in the same area is exactly the kind of event that could have silently reopened it.
