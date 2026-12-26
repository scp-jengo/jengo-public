---
title: Judging a conversational-skill experiment - where the evidence lives, and correcting an append-only verdict
source: JengoWork task 5746 (experiment-gate verdict for 2026-09-06-oracle-v2-rst-mode), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict, transcripts, append-only, session-jsonl, scratch-clone, oracle-multiverse]
relevance_to_jengo: every `[experiment-gate] ... has no verdict after 5+ sessions` task asks a backlog session to judge whether a harness change altered behaviour. Skills that fire in conversation (Oracle, RST) leave a different trail than ticket-driven changes, and a wrong verdict line cannot be edited.
---

# Judging a conversational-skill experiment

## Core claims

1. **Raw transcript grep is useless for skill-name or label searches.** `oracle-multiverse` and `[SIM]` matched
   737 of 4945 retained session transcripts, because the system-private CLAUDE.md (injected into every session)
   contains both strings. Parse the JSON and look only at `assistant` blocks: `text` blocks for output labels,
   `tool_use` inputs for a Read/Skill/Bash that loads the skill. Result for task 5746: 0 labelled outputs, 0 loads
   (one 2026-10-09 loop that prints the first 4 lines of every skill is a header skim, not a use).
2. **The transcript window starts 2026-09-17 (30-day retention).** Experiments proposed before that are blind for
   their first two weeks; say so in the evidence instead of reading the silence as "unused". Interactive Oracle sessions on
   the owner's other machines are invisible from this host too.
3. **A skill run leaves its output in a deliverable, not in logs.** The only RST run was
   `proposals/2026-09-mdj-site-awesome/PROPOSAL.md` (written 1.5 h after the skill landed, [SIM] labels, divergent branch,
   falsifier, no [VER]). It sat in the first grep's hit list; I appended the first verdict ("no RST run recorded")
   after reading only the log hits. Read EVERY hit file before asserting a negative.
4. **Verdict events are append-only; fix a wrong one with a second line, same `payload.id`.** Start the evidence with
   "CORRECTION of the previous verdict line for this id". `ExperimentGateService.LoadEvents` keeps verdicts in a plain list, so a duplicate id is
   harmless, and only `failed` lines are projected anywhere (REJECTED_EXPERIMENTS.md). Never rewrite or force-push the earlier line:
   other sessions append to the same file and the local knowledge clone is diverged.
5. **Pushing an end-of-file append from a scratch clone under concurrent appenders:** `git pull --rebase` conflicts at EOF
   (every session appends there). Do `git fetch && git reset --hard origin/main`, re-run the append, commit, push, in a short retry loop (it landed on the first retry).
   Also commit the same line in the local checkout (the gate reads the local `events/`), path-limited: `git commit -- events/session.jsonl`.

## Verdict rule used

`unknown` when the effect needs habitual adoption and the evidence is one authoring-day run plus silence; `failed` only when
there is evidence the approach was tried and went wrong (it files a documented dead end); `worked` only with organic use by later sessions.

## Reuse

Next verdict task on a conversational skill: (a) structured transcript scan (script: iterate jsonl, check `type == assistant`,
inspect `text` and `tool_use.input`), (b) grep the knowledge repo including `proposals/`, `reports/`, `research/`, read every hit,
(c) state the retention gap, (d) append, verify with `grep -c`, (e) if wrong, correct by appending.

Related: `shared-jsonl-log-append-lost-update-race-3047.md`, `experiment-gate-first-real-proposed-verdict-pair-1117.md`.
