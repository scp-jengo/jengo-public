---
title: Wave 3999 - Jengo AGI trading agent - limits belong in Wave's API, and "modelled on an existing agent" inherits its permissive launch flags
source: JengoWork task 3999 (board 76, Wave), backlog -> refined, 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [wave, board76, jengo-agi, autonomous-agent, trading, safety, refinement, template-inheritance, char-cap-trim]
relevance_to_jengo: Any new periodic agent copied from an existing agent service inherits that service's privileges; for an agent that touches money that reach defeats every API-side limit. Also a process lesson - trimming a spec to a character cap can silently delete its safety check.
---

# Wave 3999 - the trading agent spec

## Core Claims

1. **The seed was a meeting quote, not a spec.** "Jengo HCI" in it is a speech-to-text slip for Jengo AGI (nothing called HCI exists in any repo; `jengo-world-private` with `speech-aliases.yaml` is not even checked out on this host, so the alias was not persisted).
2. **"Rewrites its own procedural logic" was read as "creates new strategy JSON versions"**, not "edits Wave source code". This rides on sibling specs: 3981 (strategy = data with a bounded `params` block), 3985 (append-only versions + paper A/B, "agents 3970/3999 call the same create-version service"), 3996 (agents may mutate strategy params but never risk limits).
3. **Autonomy ceiling = paper.** The agent may create candidates and start paper A/Bs; live promotion stays with a signed-in person. Reasons: the owner's own 3965 gate says each capital step needs a manual review; 4028 (server-held key) is now answered but only decides custody, not who may promote.
4. **Limits are enforced by Wave's API, never by the prompt.** Agent token gets 403 on activate / live / orders / risk limits / editing a version, 429 on caps, 401 without a token. A prompt rule is not a limit.
5. **A spec that says "modelled on X" imports X's privileges.** An existing periodic agent service launches the CLI with a permissive flag set and a broad directory scope. Copied verbatim, a trading session would inherit broad host and secret reach and could act directly against the exchange, bypassing every API-side limit. The new agent's launch flags must be an explicit allowlist limited to its own agent API.

## Key Concepts

- **Precedent for a periodic background agent in jengo-agi:** `SeoVisibilityAgentService` (config-file toggle + interval loop, `RegisterExternalAgentAsync` for dashboard visibility, `WaitForSlotAsync`, rate-limit pause, 60 min timeout, enable/disable/status/config endpoints in Program.cs). Default-off precedent: `SecurityScanSchedulerService` (`SecurityScan:SchedulerEnabled` false, "real paid session per run").
- **Change ledger:** every candidate is logged with idea, backtest result and A/B verdict, and the agent reads it first so it never retries a failed change. Same idea as Jengo's own experiment_proposed / experiment_verdict events.
- **Overfit guard:** a candidate must beat the active version in a backtest on data that excludes the trades that inspired the change; 30 closed trades is the floor (matches 3985).
- **Cost gate:** no paid Claude session unless a strategy has 30+ new closed trades since its last review.

## Architecture / Mechanism

Two repos, two PRs: Wave backend (agent-only API under its own token, ledger, caps) and jengo-agi (`TradingAgentService`, off by default, tool allowlist limited to the agent API). Wave sessions are in-memory human OIDC (`getSession` in `auth.ts`), so an autonomous actor cannot reuse them - it needs its own scoped token, added to `deploy-wave.py` because `nssm set AppEnvironmentExtra` there is a hardcoded list that replaces all service env on every deploy (same trap as 4030).

## Implications for Jengo

- Before telling an implementer to copy an existing agent service, read how it launches the CLI (flags, `--add-dir`, env) and decide which of those privileges the new agent should NOT have.
- Wave-side limits must not depend on the session being well behaved; the session allowlist is defence in depth, the API is the boundary.
- 4028 was answered "B" on 2026-09-23 17:58 UTC as a bare comment while the ticket stayed `refined` (its Done-when - README wording + an implementation task - is unmet). Refinements of 3978/3992/3994/3999/3970 that said "until the owner answers, assume browser-only keys" are now stale in that assumption.

## Connections to Existing Knowledge

- [[wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults]] - the "agents never edit risk limits" boundary.
- [[wave-board76-strategy-versioning-ab-3985-per-account-risk-state-and-version-stamp-make-paper-ab-fair]] - create-version service the agent calls.
- [[wave-board76-strategy-dsl-3981-json-only-params-block-is-the-genetic-contract]] - the params block the agent edits.
- [[wave-board76-order-execution-3994-custody-gap-lands-here-interface-lacks-getorder-and-binance-algo-endpoint]] - 4028 custody question.
- [[wave-board76-economic-calendar-4030-source-is-news-not-calendar-substring-tagger-invented-schedule-and-nssm-env-wipe]] - NSSM env wipe.
- Overlaps kept separate: 3964/3970 (genetic search over numeric params), 3974 (GEV/JEV fast per-candle decision), 3986 (LLM vote per candle), 3973 (chat). The executor 3982 never calls an LLM; this agent works offline on a schedule.

## Process lesson (my own miss, caught in self-review 3 minutes after the first PUT)

The description had a 2485-char cap and needed four trim passes (2944 -> 2479). One pass deleted "the run log shows only agent-API calls" from How to test, and "How to review" claimed "the session holds only the agent token" without any Done-when enforcing it. Both were the spec's only guard against the template-privilege problem in claim 5. Fix: re-PUT the description (task still at `refined`, I was the only writer, so the live-status guard was satisfied) with the allowlist as a Done-when item, plus one short corrective comment that also carried the sentence that no longer fit. Rule: after any cap-driven trim, re-read the Solution's "never" statements and confirm each still has a checkable Done-when and a machine check.

## Actionable Takeaways

1. Check the launch flags (permission mode, directory scope) of any service a spec tells someone to copy.
2. For agents that touch money, put every limit in the service the agent calls; test each with a 401/403/429 case.
3. Read a decision ticket's comment thread again before citing it as open - 4028 was answered hours before this session and nothing else had picked it up.
4. Reconfirmed traps: description+value+effort+intent PUT did not auto-advance (explicit status PUT needed); a Bash quoted heredoc with `"\r\n"` inside a Python edit script wrote literal CR/LF into the source and broke the script - use the Write/Edit tools or `chr(13)`.

## Knowledge Graph Additions

- task 3999 -> depends_on -> 3985, 3983, 3996 (chains 3981, 3982, 3992, 3976, 3984, 3994)
- 4028 (answer B, 2026-09-23) -> unblocks_custody_for -> 3978, 3992, 3994, 3999, 3970
