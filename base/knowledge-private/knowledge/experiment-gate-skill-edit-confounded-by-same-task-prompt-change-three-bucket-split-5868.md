---
title: Confounded skill experiment - an urgency-in-refinement skill edit landed one day after the prompt change that already produced the behaviour
source: JengoWork task 5868 (experiment-gate verdict for 2026-10-12-urgency-in-refinement-skill), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, confound, refinement-skill, urgency, agent-logs]
relevance_to_jengo: a skill/rule edit is often paired with a code-side prompt change for the same task; judging the skill alone from before/after counts credits it with the prompt's effect.
---

# Judging 2026-10-12-urgency-in-refinement-skill

1. **Measurement (agent logs, `Type: ClickUpTask_BACKLOG`, 2026-10-05..19):** count logs whose tool_use payload carries value+effort, and how many of those also carry
   `urgency`. Use regex `urgency[\\"]*\s*:\s*\d` - the payloads are JSON-escaped inside the log line (`\\": 5`), and a pattern written as `\*"?` silently matched nothing (0 hits looked like "nobody sets it").
2. **Three buckets, not two.** jengo-agi eaf6f1f (urgency in prompts + TASK_SCORES whitelist, task 5334) was deployed 2026-10-11 21:11Z; the skill commit 30515af is 2026-10-12 20:05Z.
   - before prompt: 135 payload sessions, 1 with urgency
   - prompt only: 23, 23 with urgency
   - prompt + skill: 153, 152 with urgency
3. **Conclusion:** the expected effect happened (1/135 -> 152/153) but the prompt alone already gave 23/23; the skill edit adds nothing separable. Verdict `unknown` (effect real, skill's share not identifiable), not `worked`.
4. Rule: before judging a skill-text experiment, `git log -S<key term>` the jengo-agi prompts and the self-deploy log for a code-side change to the same behaviour and bucket around BOTH dates.

Related: `experiment-gate-watchdog-prompt-verdict-golive-is-first-selfdeploy-exposures-in-agent-logs-n1-5869.md`.
