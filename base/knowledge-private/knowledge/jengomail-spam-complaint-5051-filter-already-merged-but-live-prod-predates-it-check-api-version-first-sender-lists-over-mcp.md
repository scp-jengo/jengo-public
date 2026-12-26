---
title: JengoMail 5051 - "the filter filters nothing" was a merged-but-undeployed filter; read the project's own notes and /api/version before building, then close only the real gaps
source: JengoWork task 5051 (board 37, TODO dispatch), <github-org>/jengomail PR #67, 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [jengomail, spam, deploy, api-version, mcp, proposals, test-di, duplicate-scope]
relevance_to_jengo: any ticket that reads like a fresh feature request for something a sibling task already shipped, any JengoMail change that adds a proposal action type, and any constructor change on a service that tests build by hand
---

# Core claims

1. **The ticket described a feature that was already on `develop`.** the owner's 5051 ("info@ is flooded, `list_rules` is empty, build a layered filter") was written after tasks 4954 (explainable spam scorer, PR #65) and 4960 (AI grey band, PR #66) had merged. Nothing in the ticket mentions them. The dispatch prompt's "known project context" listed the 4954/4960 notes by file name; reading them first turned a from-scratch build into a gap analysis.
2. **Why it still looked broken: production predates the filter.** The live app's `GET /api/version` (added by task 4291) returned `ef5653a` = the merge of #64, i.e. before #65. JengoMail has no auto-deploy (`README`: a merge does not go live), so the filter never ran on info@. Check `/api/version` against `git log origin/develop` before treating "X does nothing" as a code bug. Same family as [[jengomail-testing-failed-after-merge-no-autodeploy-diagnostic-3226]].
3. **Gap analysis method that was quick and decisive:** write the ticket's own patterns as test rows first (spam rows + the legit senders the acceptance list names), run them against the existing scorer, and only change what fails. 35 rows: 31 passed untouched, the 4 failures were two brands (Aramex, Gemeente Energieloket). No scorer redesign was needed.
4. **"Rules via MCP" meant sender lists, not `create_rule`.** `create_rule` already existed as a proposal tool, but filter rules (`MailRules`) only run on a manual "run now" or the opt-in sweep ([[jengomail-rules-engine-no-age-condition-sweep-disabled-by-default-3234]]); the spam allow/block lists are consulted on every new INBOX mail. So the useful MCP surface is `list_spam_senders` plus approval-gated `block_sender` / `allow_sender`.

# Mechanics worth reusing

- **Adding a proposal action type** in JengoMail touches: `ProposalActionTypes` + `All` (API-key scoping and the policy dropdown read it), an `AgentService.BuildTools` entry, `ProposalExecutionService.ExecuteAsync` + `Summarize`, and a validation step in `HandleWriteToolAsync` so a bad parameter is refused before a proposal row exists. The frontend needs nothing: action types come from the API as raw strings.
- **API keys cannot be edited** (only create/revoke) and store their action-type list explicitly, so existing keys never gain a new type; whoever wants Jengo to use `block_sender` must issue a new key that ticks it.
- **Optional constructor parameter to protect hand-built test containers.** Tests in this repo build their own `ServiceCollection` with `AddScoped<ProposalExecutionService>()`. Adding a required `SpamFilterService` parameter would break every one of them ([[jengomail-merge-hand-rolled-test-di-container-stale-after-sibling-adds-constructor-dependency-1733]]); `SpamFilterService? spam = null` keeps them compiling, production still injects it, and the one code path that needs it throws a clear error when it is missing.
- **Brand list wildcard:** a brand whose real senders cannot be enumerated ("Gemeente Energieloket" - hundreds of gemeenten) gets a leading-dot entry (`".nl"` = any .nl domain). Costs: a spoof from a .nl domain is not flagged by this signal. Benefit: the acceptance rule "gemeente mail stays in INBOX" holds.
- **Calibration limit to state plainly:** no inbox access in the session, so the rows are patterns from the ticket text, not saved messages. Say so in the PR and the confidence comment instead of claiming the real inbox was verified.

# JengoWork detail

- `implementation_confidence` was already 70 before the session started (nothing in the comments explained it). Overwrite it with the session's own judgment and say "70% -> N%" in the score comment.
- Board 37 lane path worked as documented: `todo -> busy` (with the "Started" comment) then one PUT `{status: review, implementation_confidence}` ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).

# Connections

[[jengomail-spam-filter-4954-domain-authentic-brand-impersonation-spam-dmarc-cannot-catch-explainable-score-calibrated-on-real-inbox]], [[jengomail-spam-phase2-4960-refined-cold-outreach-scores-zero-grey-band-cannot-see-it-new-folder-is-auto-ham]], [[jengomail-4291-cherry-pick-port-leaves-repos-diverged-ancestry-merge-tree-proof-plus-sdk-sha-deploy-traceability]] (the `/api/version` endpoint), [[jengomail-proposal-pipeline-reusable-for-ai-api-key-access-3379]].

# Actionable takeaways

- When a ticket asks for something big on a project with recent sibling tasks, read the sibling notes named in the prompt first and diff the ticket against `origin/develop` before allocating anything.
- For JengoMail "doesn't work" reports, compare `/api/version` to `origin/develop` first; if prod is behind, the fix is a deploy (the owner's go), not code.
- Deploy is still open for 4954/4960/5051: after it, Edit account -> Spam filter -> "Check inbox now" for the backlog.
