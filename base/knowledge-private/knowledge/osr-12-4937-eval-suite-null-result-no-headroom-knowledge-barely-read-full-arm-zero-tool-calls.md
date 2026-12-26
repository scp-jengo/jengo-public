# OSR-12 (task 4937): eval suite built, first run is a weak null - no headroom, knowledge barely read

Repo owner/jengo, PR #5, worktree <jengo-root>-dist-4937 (resumed a stale WIP: harness + 18 tasks existed,
no scored run, no docs). Harness: eval/jengo_eval.py; run dir outside the repo (C:\temp\osr12-4937\final).

## Result and why it is weak
5 arms x 18 tasks x 2 reps = 180 fresh `claude -p` sessions (Sonnet) graded blind by Opus: bare 97, distilled 96,
ablations 96, full 94; all paired CIs span 0. Two structural reasons it proves nothing either way:
1. No headroom: 12-14 of 18 tasks score 95+ even for the bare model.
2. Knowledge not consulted: distilled sessions read BOOTSTRAP.md in ~47% of cells and 0.2 knowledge files per cell; the
   `full` arm made ZERO tool calls (only its launcher prompt acted). Ablating files nobody opens is a guaranteed null.
The harness's own trace table ("did the sessions actually use the instance?") is what exposed this - keep it in every report.

## Rules for the next round
- Check headroom and consultation BEFORE interpreting ablations; design tasks that can only be passed by reading
  instance-specific lineage, and make the task text require opening files.
- Do not tune the baseline on n=2 criterion gaps; they are leads. Same-family grader and subject is a known limit.
- Cost: 180 sessions ~12 min, ~5.70 USD subject (cheap); `run`/`judge` are resumable with --time-budget.
- Published results must carry no raw answers of the private `full` arm; the external arm config is git-ignored.

Related: [[osr-04-4929-privacy-gates-history-scan-fails-on-main-semantic-ledger-never-attests]],
[[osr-08-4933-installer-git-isolation-resume-of-dead-run-and-lane-transition-todo-busy-review]].
