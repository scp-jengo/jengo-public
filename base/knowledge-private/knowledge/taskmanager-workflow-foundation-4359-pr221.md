TaskManager workflow foundation: Phases + explicit transition graph (task 4359, PR #221)
==========================================================================================

Foundation task of a 7-task workflow-engine spec series (#4359-#4365). Two
new pieces, both additive and low-risk despite the large described scope:

1. **Phase entity** grouping a board's swimlanes, backfilled from each
   lane's existing `LaneKind` (Intake/Refinement -> Refinement,
   Ready -> Planning, InProgress/Review/Testing -> Execution,
   Done/Closed -> Terminal) rather than requiring an admin to configure
   grouping from scratch. `PhaseBackfillService.Run` (idempotent, startup
   self-heal) covers every existing board; `AssignForNewBoardAsync` covers
   a board created after this ships.

2. **`VerifyGateService.CheckTransitionGraph`**: a swimlane's existing
   `DefaultTransitionsJson` (previously just a set of suggested one-click
   buttons, never enforced) becomes the real, enforced allow-list for a
   move, matching the literal task ask ("no transition is implicitly legal
   merely because both lanes exist").

Key design decision, worth reusing as a pattern: **enforcement is opt-in
per board** (`Board.EnforceTransitionGraph`, default false), not turned on
globally. The reason isn't hypothetical — several of TaskManager's own
EXISTING xUnit tests (`VerifyGateApiTests.AgentMove_intoTestingLane_isAllowed`
etc.) move a task directly `todo -> testing`, an edge the seeded
`DefaultBoardFactory.DefaultTransitions` graph never lists (only
`todo -> busy/blocked`). Turning strict enforcement on unconditionally
would have silently broken these on deploy, because `DefaultTransitionsJson`
was designed and populated as a UX suggestion, never audited as a complete
allow-list. Running the full existing test suite against a NEW gate before
deciding its default is what surfaced this — reading the source alone
would not have; the seeded graph "looks" complete on paper.

General lesson: when a task asks to turn a previously-advisory/suggested
data field into a hard-enforced constraint, run the EXISTING test suite
(not just your new tests) before deciding whether the new constraint can
default to "on". A green existing suite after the change is not just a
regression check here — it's evidence for or against a design choice
(opt-in vs. on-by-default) that source reading alone cannot settle.

## CRLF trap recurrence — a bulk `open(path, 'w')` text-mode Python write

Recurrence of the documented pitfall in
[[taskmanager-worktree-crlf-vs-lf-index-makes-diff-vs-branch-lie-and-suite-flake-baseline-3714]],
but from a NEW mechanism this time: a small `python -c "...content =
content.replace(old, new); open(path,'w',encoding='utf-8').write(content)"`
one-liner used to bulk-fix 2 repeated call sites in `BoardsController.cs`
silently flipped the WHOLE FILE from LF to CRLF, because Python's default
text-mode write on Windows performs universal-newline translation
(`\n` -> `\r\n`) regardless of what line endings the read content had.
`git diff` against the committed HEAD (not yet pushed) then showed
"1308 lines changed" for what was actually a ~35-line edit — caught before
push by (a) noticing the diffstat was implausibly large for the edit made,
and (b) `git show <ref>:<path> | python -c "... count CRLF vs LF ..."`
compared directly against `origin/develop`'s own blob.

**Rule going forward: NEVER open a file in Python's default text mode
(`open(path, 'w')` / `'r'`) to bulk-edit an existing tracked file in this
repo (or likely any repo without `.gitattributes` normalizing line
endings) — always open in binary mode (`'rb'`/`'wb'`) and do the
replace on bytes, or write the fix via the Edit tool per-occurrence
instead of a bulk script.** If a bulk script already ran and the diffstat
looks suspiciously close to the whole file, verify with
`git show HEAD:<path> | python -c "..." ` (count `\r\n`) against
`git show origin/<base>:<path>` BEFORE pushing — a one-line byte-mode
re-normalize (`data.replace(b'\r\n', b'\n')`) + `git add` fixes it as a
clean follow-up commit with no functional change.
