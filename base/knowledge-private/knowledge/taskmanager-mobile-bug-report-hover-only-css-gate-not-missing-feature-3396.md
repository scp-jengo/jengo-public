---
title: TaskManager mobile "X doesn't work" bug reports may be a hover-only CSS gate, not a missing feature
source: JengoWork task 3396 refinement session, 2026-09-14
type: pattern
date_integrated: 2026-09-14
tags: [taskmanager, refinement, mobile, css, hover-gate, touch-target]
relevance_to_jengo: refinement sessions on any repo with a shared (non-mobile-specific) component tree should check CSS visibility/hover gates before assuming a mobile-framed complaint means the feature is entirely absent
---

# TaskManager mobile "X doesn't work" bug reports may be a hover-only CSS gate, not a missing feature

## Core Claims
1. TaskManager's Sidebar.tsx is ONE shared responsive component for desktop and mobile (toggled via a `mobileOpen` prop/CSS drawer) - there is no separate mobile component tree.
2. Its board actions ("...") kebab button is CSS-gated to `visibility: hidden` by default, `visible` only on `.tree-row:hover` (App.css:408-409), with NO override inside the `@media (max-width: 768px)` block (App.css:527-591) and no `@media (hover: none)` rule.
3. On a touch device with no persistent hover, this makes the button unreliable/impossible to open in the ordinary case - not a total absence of the feature, but a reachability gate.
4. A backlog ticket phrased as "X doesn't work on mobile" for a feature/menu that DOES exist in the shared component can therefore point at this class of gate rather than a literally missing UI element - worth checking before drafting a spec that assumes pure absence.

## Key Concepts
- **Hover-only visibility gate:** `.parent:hover .child { visibility: visible }` pattern common for decluttering a list-row's action buttons on desktop; silently breaks on touch without an explicit override.
- **Shared responsive component:** one component serving both breakpoints via CSS/props, as opposed to a dedicated mobile component - means "missing on mobile" and "missing entirely" are NOT synonymous claims.

## Key Relations
- A ticket's "on mobile" framing is evidence pointing at a reachability/CSS gate, not proof the underlying feature is unbuilt.
- Fixing only the named feature (e.g. add a Rename menu option) without also fixing the reachability gate leaves the mobile use case from the ticket title still broken - the gate is a hard blocker for the literal ask, so it belongs in the refined scope, not treated as out-of-scope polish.

## Architecture / Mechanism
Grep the target CSS for the component's action-button class (`.tree-action` here) for `visibility`/`opacity`/`display` rules gated by `:hover`, and check whether the responsive `@media` block for the mobile breakpoint (or a `@media (hover: none)`/`(pointer: coarse)` rule) overrides it. If not, the button is present in the DOM and functional in code, but effectively unreachable by touch.

## Implications for Jengo
- During refinement (not just implementation) of any "doesn't work on mobile" ticket, grep the relevant CSS for hover-gated visibility on the described control before writing the Problem/Solution as if the feature is simply absent.
- If a hover-only gate is found, fold a minimal touch-visibility fix into the refined Done-when list - it's necessary to satisfy the literal request, not scope creep.

## Connections to Existing Knowledge
- Sibling to the general "responsive CSS can pass every automated check yet still fail visually" caution already logged for headless UI verification (`responsive-css-text-squeeze-without-horizontal-scroll.md`, referenced from jengo-system-private/CLAUDE.md's UI-verification list) - same family of "CSS resolves with no error, but the real-world outcome is still broken" bug, just at the interactivity layer (hover-reachability) instead of the layout layer (text wrap).

## Actionable Takeaways
- Refinement checklist addition for TaskManager (and any repo with a shared desktop/mobile component): before speccing a "missing on mobile" ticket, grep the component's CSS for `:hover`-gated visibility on the control in question, and if found, fold the touch-visibility fix into the spec's own scope rather than treating it as a separate issue.
