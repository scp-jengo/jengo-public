# Experiment gate: expected-effect notes for every harness change

## The rule

Rules, skills and agent instruction files (for example `CLAUDE.md`) are the agent's own harness. Changing them is an **experiment**, and experiments without measured outcomes are how ineffective changes stick around forever and how failed approaches get retried with no memory that they failed.

Therefore, every commit touching rules, skills or an instruction file should be accompanied by ONE `experiment_proposed` event (appended to an events log kept next to your knowledge base) stating in one line what observable effect the change is expected to produce. A suggested line shape: `id`, `target` (the bare repo-relative path of the changed file, exactly as `git log --name-only` reports it), `expected_effect`, and `commit` (the sha of the content commit itself).

Two matching pitfalls when a scheduler tries to link proposals to commits:

- `target` must be the bare path, not a descriptive string. A descriptive target never equals the real path and the commit gets flagged as unproposed anyway.
- `commit` must be the content commit's own sha, never a later merge commit sha, or the de-duplication treats the change as still unproposed.

## The loop

1. **Before changing anything:** read the list of rejected experiments. If your intended approach is listed there, it is a documented dead end. Do not retry it without new evidence.
2. **With the change:** append the `experiment_proposed` event in the same session as the commit.
3. **Later:** a session that can judge whether the expected effect actually happened appends an `experiment_verdict` event (`worked` / `failed` / `unknown` plus one line of evidence, same `id`).
4. **Automatically (optional):** failed verdicts are projected into the rejected-experiments list (a generated file, never hand-edited); harness commits with no proposal, and proposals with no verdict after N sessions, are flagged as tasks by a daily job.

## Why this shape

- One line each: the gate must stay cheaper than the change itself.
- Events, not prose: the human narrative log stays human; the gate needs a typed, greppable machine layer.
- Flags become tasks, never chat messages.

## Rules for ANY automated scanner that files tasks

An unattended scanner once dumped 35+ near-identical, unscored tasks straight into the "todo" lane, flooding the human-prioritised queue. Every scanner that creates tasks from automated findings must follow all four rules:

1. **File in a refinement or backlog lane, never "todo".** A finding is a candidate for prioritisation, not a pre-approved next action.
2. **Score every created task** (value, effort, urgency, confidence) from the scanner's own evidence, never a copy-pasted constant across dissimilar findings. Fixed constants are acceptable only for a genuinely uniform, mechanical finding class.
3. **De-duplicate against the FULL task history** (all statuses, not just open work) and match on the underlying issue rather than exact wording. Never re-file a finding that already has a task in any status.
4. **Batch same-class items into one rolling task**, never one per commit, URL or instance. Append new evidence as a bullet to an existing open task for that finding class.
