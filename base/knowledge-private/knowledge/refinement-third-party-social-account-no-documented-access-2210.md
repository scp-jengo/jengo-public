---
title: Refinement pattern — task cites a third-party social account Jengo has no documented access to
source: JengoWork task 2210, board 43 (a client project)
type: pattern
date_integrated: 2026-09-06
tags: [refinement, needs-input, decision-proposal, art-revisionist, instagram, third-party-access]
relevance_to_jengo: recurring refinement fork not yet covered by the existing skill pitfalls — a backlog ticket assumes Jengo can act on "our X" (a social account, a SaaS dashboard, any third-party surface) where no account/handle/credential is documented anywhere in Jengo's own systems
---

## What happened

Task 2210 read, in full: "On Instagram we have these icons, that's not our style they have to go: ✦🎨✨" — no account handle, no link, no further detail. Before drafting a spec, checked whether this was even actionable:

1. `a client project.com` homepage/footer — no Instagram link anywhere (only Twitter share meta tags).
2. Vault — no project or credential named Instagram (or anything Art-Revisionist-social related); `vault-api.py search` doesn't actually filter, it just dumps the full project list (known gotcha, `a client project-github-org-already-complete-2212.md`), so a project-name-level check was as far as it's safe to go without pulling unrelated secrets.
3. `jengo-registry-machine` project record for a client project — no social credential listed.
4. Sibling tasks on the same board — task #1711 ("Social Media Auto-Post to All Platforms") is the only Instagram-adjacent work, and it's unbuilt, sitting at `someday`. No code-driven caption/icon generator exists to be the actual bug.

Conclusion: this is not a code bug and not a refinable spec in the normal sense — it's a request to edit content on a live third-party platform Jengo cannot even confirm exists for this brand, let alone log into.

## The pattern (generalizable)

When a backlog ticket assumes Jengo (or "we") controls some external surface — a social account, a third-party dashboard, an email list, anything not in this codebase — do NOT draft a normal implementation spec from the ticket's stated premise. First verify the surface is real and reachable:
- grep the live site/app for a link to it
- check the vault by project NAME only (a targeted `search` on this vault dumps everything, so don't go credential-by-credential fishing beyond what the task needs)
- check the project registry for a documented account/credential
- check sibling tasks for related unbuilt features that might explain why no such integration exists yet

If all of these come up empty, this is a `needs input` case, same family as pitfall #21 (sibling-at-needs-input) and the human-only-actionable pattern in CLAUDE.md, but distinct from both: it's not that a decision is needed between two valid technical approaches, and it's not a credential Jengo knows about but lacks — it's that the very existence and ownership of the account is unconfirmed. Write the Decision proposal (per the mandatory needs-input procedure) offering: (A) human does the trivial edit directly, (B) human hands Jengo real access + a credential so it's actionable going forward, (C) the account may not even belong to this brand, verify first. Recommend (A) by default when the fix looks like a small one-off edit — standing up login automation for a platform with aggressive bot/2FA detection (Instagram specifically) is disproportionate for a single cosmetic fix.

## Reuse

Any future ticket phrased as "our [platform] has X, fix it" where the platform is not the codebase itself: run the same 4-point existence check before treating it as refinable scope. Don't let the ticket's confident phrasing ("we", "our") stand in for verified ownership/access.
