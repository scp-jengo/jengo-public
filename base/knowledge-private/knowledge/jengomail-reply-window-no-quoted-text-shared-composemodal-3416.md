---
title: JengoMail reply window has no quoted-original-text block; compose+reply share one component
source: JengoWork task 3416 refinement session (board 37, JengoMail)
type: discovery
date_integrated: 2026-09-14
tags: [jengomail, refinement, react, composemodal, signature]
relevance_to_jengo: prevents drafting a spec against a UI feature (quoted-reply layout) that does not exist in this codebase yet
---

# JengoMail reply window has no quoted-original-text block; compose+reply share one component

## Core Claims
1. `frontend/src/ComposeModal.tsx` is the ONE component used for both new-message compose and reply (`mode: 'new' | 'reply'`), opened from `frontend/src/views/MailView.tsx` (`setCompose('reply')` on the Reply button).
2. The reply body starts as `''` (`useState('')`), same as compose — there is no quoted-original-message block, no "On ... wrote:" marker, nothing inserted into the body on open, for either mode.
3. Server-side, quote-marker recognition ("Op ... schreef" / "On ... wrote:") exists only in `StyleProfileService.cs`, used to STRIP quoted text out of a user's own SENT mail when building an AI style profile — not to insert quoting into a reply.
4. A backlog task ("Handtekening: automatisch invoegen in reply-venster", task 3416) assumed reply-window quoting already exists, phrasing its done-when as "signature above/below the quoted text, depending on the current layout." That layout does not exist.

## Key Concepts
- ComposeModal shared-component pattern: any reply-specific behavior (quoting, signature placement) must branch on the `mode`/`replyTo` prop inside this one file, not a separate reply component.

## Implications for Jengo
Any future JengoMail task about reply-window content (quoting the original message, signature placement relative to a quote, "reply above/below" conventions) needs a NEW quoting feature built first — it is not already there to hook into. When refining such a task, do not take a Dutch ticket's "geciteerde tekst" framing at face value; grep `ComposeModal.tsx` and `MailView.tsx` first.

## Connections to Existing Knowledge
- Related family: tasks 3412 (signature DB column), 3413 (GET/PUT /api/account/signature), 3414 (settings page), 3415 (compose auto-insert) — all backlog as of 2026-09-14, all predecessors or siblings of 3416.

## Actionable Takeaways
- Before refining/implementing any reply-window content task, confirm whether quoted-original-text insertion exists yet (it did not as of 2026-09-14). If not, write the spec to behave like compose for now and note the future-quoting case as a forward-looking Done-when item instead of assuming it's already built.

## Addendum (2026-09-14, task 3415 refinement)
- 3412's own title ("DB-kolom + migratie op MailAccount of AppUser") leaves an unresolved design fork baked into the family: is a signature scoped per mail account or per user? 3413's endpoint name (`/api/account/signature`, singular "account") suggests per-account, but nothing confirms it yet since 3412/3413 are still unbuilt.
- Applied the refinement skill's HARD PREDECESSORS rule to 3415: rather than bouncing to `needs input` because 3412/3413/3414 aren't built, named them explicitly as predecessors in the spec's Technical notes and still moved 3415 to `refined`. This is the correct move per the skill doc — an unbuilt predecessor chain is sequencing info, not a the owner judgment call — but the per-account-vs-per-user ambiguity above is a genuine open question that should get settled when 3412 itself is refined, since it constrains every downstream task's API shape (3413, 3415, 3416).
