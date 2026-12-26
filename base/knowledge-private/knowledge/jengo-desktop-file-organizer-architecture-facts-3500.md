---
title: Jengo Desktop File Organizer epic (3496-3501) - concrete architecture facts for whoever implements
date: 2026-09-16
task: 3500 (JengoWork board 11, Jengo Desktop, refinement session)
---

## What

Sibling to [[jengo-desktop-file-organizer-epic-3496-3501-reference-files-unreachable]]. That note
says "don't chase the E:\ reference files, the task descriptions' own prose is authoritative" -
this note adds the concrete repo facts a refiner or implementer of ANY task in the 3496-3501 epic
will need, confirmed by direct investigation of `<jengo-root>-desktop` on 2026-09-16 (all six
tasks were still `backlog` at the time):

- **`PermissionBroker` does not exist as a class.** ARCHITECTURE.md's prose still calls the
  approval/consent component "PermissionBroker", but the real, only class is
  `src\JengoDesktop.Host\PolicyEngine.cs`. Use `PolicyEngine` in any refined spec, not
  `PermissionBroker` - the prose name is stale documentation, not a second component.
- **`TaskRunner.cs` (`BackgroundService`, ~109 lines) only runs the single LLM-worker-prompt
  pipeline** (`IWorker.RunAsync`, implementations `ClaudeCliWorker`/`CodexCliWorker`/`OpenAiApiWorker`).
  It has no hook for a distinct "organizer" task type. A file-organizer background loop (task 3499)
  needs its own sibling `BackgroundService`, not a plug into `TaskRunner`.
- **No file-move, hashing, or Recycle-Bin code exists anywhere in the repo** (confirmed via grep
  for `SHA256`/`ComputeHash`/`File.Move`/`SHFileOperation`/`Microsoft.VisualBasic.FileIO`). Task
  3500 (move-log/undo/collision-handling) is genuinely new infrastructure, not a wire-up job.
- **No test project exists in the solution at all** - `JengoDesktop.slnx` lists only
  `JengoDesktop.Host` and `JengoDesktop.Shell`, no xunit/nunit project anywhere. Whichever task in
  this epic ships first unit tests will need to scaffold the first test project too; say so
  explicitly in that task's Technical notes so the implementer isn't surprised.
- **Reusable patterns to mirror (not reuse directly, none of it is generic yet):**
  `TaskStore.cs` for JSON persistence (`JsonSerializer` + static options + `lock` + full-rewrite),
  `EmbeddingIndexService.cs` for SQLite (`Microsoft.Data.Sqlite`, already a package reference),
  `PolicyEngine.Audit()` for JSONL-append audit-log style, `DataDirectory.Resolve(config)` for
  where any new store should live (`%LOCALAPPDATA%\JengoDesktop`, overridable via
  `JengoDesktop:DataDir` for tests).
- Stack: .NET 10 (`net10.0`), ASP.NET Core Web SDK, `Nullable`+`ImplicitUsings` enabled.

## Addendum (2026-09-16, task 3498 refinement)

- **`JengoTaskStatus.WaitingApproval` already exists** (`Models.cs:7`, one of five values on the
  generic `JengoTask` enum: Pending/Working/WaitingApproval/Done/Failed) and
  `JengoDesktop.Shell\TrayApplicationContext.cs:273` already has a `case "WaitingApproval":` that
  fires a real tray notification ("Jengo needs you" / opens `/#tasks`). The web dashboard
  (`wwwroot/index.html:518`) already filters tasks by this status too. **Nothing in the repo ever
  sets a task to `WaitingApproval` or resumes one out of it** (zero hits for the string outside
  those three UI-only spots) — it is a wired-but-dead status. Task 3498 (proposal/approval flow)
  is what makes it real for the file organizer; it is not a new status to invent, and the Shell
  notification plumbing is reusable as-is (it just needs to deep-link to the specific proposal
  instead of the generic task list).
- There is also an unrelated `ConsentGrant`/`ConsentStore` system (`Models.cs`, data-sharing
  consent categories/levels — LOCAL_ONLY/REMOTE_ON_DEMAND/SYNCHRONIZED) and a separate
  `ApprovalsWindow.cs` (a WebView2 embed of JengoWork's own vault-credential approvals inbox,
  `tasks.a client project.com/approvals`). Neither is the file-organizer's move/delete approval
  mechanism — don't reuse either directly, but `ConsentStore`'s pending/handled-request
  bookkeeping pattern (`PendingServerRequests`/`HandledServerRequests`, approve/deny mutates a
  versioned grant) is a reasonable shape to mirror for per-block approve/reject state if
  `PolicyEngine` itself doesn't already fit.

## Why it matters

Every one of 3496-3501 will independently re-derive these same facts if a refiner/implementer
doesn't check this note first - confirmed already needed once (task 3500's own refinement, this
session) and will recur on 3497/3499 specifically (both plug into `TaskRunner`/`PolicyEngine`
naming the same way).

## How to apply

Before refining or implementing any remaining backlog task in this epic (3497, 3499 as of this
writing - 3501 is already refined, 3500 and 3496/3498 were touched this session), cite
`PolicyEngine.cs` (not PermissionBroker) and check whether a sibling task has already added the
solution's first test project before assuming one still needs to be scaffolded.

## Addendum (2026-09-16, task 3497 refinement)

- **3497 (rules-engine/classification) has no hard predecessor within this epic** - it is the
  opposite direction from 3499/3500 (which correctly named 3496+3498 as hard predecessors,
  because they consume the scan pipeline / approval flow). 3496's own description lists
  CLASSIFICEER as pipeline step 2, i.e. `OrganizerService` (3496) will call INTO 3497's
  classifier, not the other way around. Don't reflexively add a `HARD PREDECESSORS: 3496` line
  to 3497 just because every other sibling in the epic has one - check which direction the call
  actually goes first.
- As of this session, 3496 is still `backlog`; 3497, 3498, 3499, 3500, 3501 are all `refined`.
  3496 (the epic/scan-pipeline task itself) is the one remaining piece to refine.

## Addendum (2026-09-16, task 3528 refinement - 7th sibling, folder-level scanner)

- **3528 is a 7th task in this family, not part of the original 3496-3501 numbering** - it adds a
  SECOND scanner to `OrganizerService` that evaluates whole FOLDERS of a root (drive/homedir)
  rather than individual files: temp-family consolidation, orphaned-repo detection (via
  `jengo-registry-machine/projects/PROJECTS.md`, itself stale since 2026-06-14 - a registry miss
  is scored "unknown", not "orphaned"), worktree-leftover detection (via `git worktree list` on
  the candidate main repo), LLM-assisted topic-clustering, and off-path secret-scanning (reusing
  3501's heuristics on loose root files instead of only Downloads-style targets). Named 3496,
  3498, and 3500 as hard predecessors (scan pipeline, approval flow, move/undo log respectively) -
  same predecessor-chain-not-needs-input reasoning as the rest of the epic. Scored effort 13,
  a step above every other sibling (5-8), because it bundles five independent detectors plus a
  fast-enumeration requirement in one task - worth a closer look if it turns out too large to
  build as a single implementation pass.

## Addendum (2026-09-16, task 3496 refinement - epic complete)

- **3496 itself was refined last, resolving the apparent circularity**: 3496 (OrganizerService)
  calls INTO 3497's classifier per the note above, yet 3499/3500 name 3496 as a hard predecessor -
  so which one builds first? Resolution used: scope 3496 to build its OWN minimal, working default
  classifier behind an `IFileClassifier` interface (basic first-match-wins regex/extension rules),
  NOT to depend on 3497 being built first. 3497 later swaps in the full rules-engine + LLM fallback
  behind the same interface. This makes 3496 buildable standalone (no predecessor within the epic)
  while still being a true predecessor for 3499/3500/3498, which need a working proposal pipeline
  to plug approval/execution/background-mode into.
- 3496 was also scoped to explicitly EXCLUDE file move/delete (that's 3500's job) and approval
  gating (3498's job) - it stops at generating a dry-run JSON proposal. Worth preserving this
  boundary in any later re-scope: don't let 3496's implementation creep into doing the move itself
  just because it would be "easy to add".
- All 6 tasks in the epic (3496-3501) are now `refined` as of this session. Epic is ready for
  implementation dispatch - 3496 is the correct first build target given the dependency shape above.

## Addendum (2026-09-17, task 3498 implementation - PR #34)

3498 shipped ahead of 3496 (built/tested against a hand-built proposal per its own predecessor
note), adding `OrganizerModels.cs`/`OrganizerProposalStore.cs`/`OrganizerApprovalService.cs` +
`POST /api/organizer/proposals` (creates the JengoTask AND the proposal in one call - useful for
3496 to call once it exists, and for ad-hoc testing until then). Two structural traps found via a
live Playwright pass (NOT caught by unit tests using a mocked `IOrganizerActionExecutor`) that will
bite 3499/3500 too if not read first:

- **`TaskStore.Create()` defaults every new `JengoTask` to `Pending`, and `TaskRunner`'s
  `BackgroundService` polls `NextPending()` every 2 seconds on its own thread, unconditionally
  feeding whatever it finds into the LLM-worker pipeline (`ClaudeCliWorker` etc.) as a chat prompt.**
  Any task type that must never go through that pipeline - the organizer's scan-task included - has
  a real race: create it as Pending, then transition it to another status a moment later, and
  `TaskRunner` can grab it in between (confirmed live: it printed "Task failed due to an internal
  error" on the organizer's own task before the code's own status-set call landed). Fixed by adding
  an optional `status` parameter to `TaskStore.Create()` so the caller creates the task directly in
  its real target status, never passing through Pending at all. **3499's background loop (and any
  other future WaitingApproval-producing feature) needs the same treatment** - don't call
  `TaskStore.Create()` with default status for a task TaskRunner should never touch.
- **A tri-state block-decision UI/state-machine ("Move OK" / "Also delete OK" / "Skip") must
  resolve EVERY sub-decision on EVERY path, not just the one the button name implies.** The first
  cut of `ApproveMove` only set `DeleteDecision = Skipped` when the block had zero delete
  candidates, leaving it stuck at `Pending` forever for a block that DID have candidates - and since
  the approval service treats a block as fully decided once `MoveDecision != Pending`, there was no
  remaining code path that could ever resolve it. Fixed: "Move OK" always resolves the delete half
  to `Skipped`, unconditionally. General lesson for 3500 (which will extend this same block-decision
  shape with real move/execute semantics): a "no" on one field can't be conditional on unrelated
  data (candidate count) when there is no separate action to supply that "no" later.

Both were only caught by seeding a real hand-built proposal through the live API and driving the
actual UI with Playwright (`page.goto('/#organizer')`, click each button, re-fetch and check the
JSON) - the 12 unit tests (mocked executor, no HTTP layer, no `TaskRunner` instance running) passed
clean the whole time. Worth repeating this live pass for 3499/3500 rather than trusting unit tests
alone, given the same structural traps are likely still lurking in the parts of this epic that
touch `TaskStore`/`TaskRunner` or extend the block-decision shape.

## Addendum (2026-09-17, task 3528 TODO dispatch - blocked)

Confirmed live: as of this session, **3496 (OrganizerService/scan pipeline) and 3500 (move/undo
log) are STILL `todo` with ZERO code in the repo** - `git ls-tree -r origin/develop` shows no
`OrganizerService.cs` anywhere, and a grep for `SHA256`/`ComputeHash`/`MoveLog`/`UndoLog` on
develop hits nothing but unrelated installer scripts. Only 3498 has real code, and only on its own
unmerged branch (`task/3498-organizer-approval-flow`, PR #34, status `review`): `OrganizerModels.cs`,
`OrganizerApprovalService.cs`, `OrganizerProposalStore.cs`, plus the epic's first test project
(`JengoDesktop.Host.Tests`).

3528 (folder-level scanner, a 7th sibling not in the original 3496-3501 numbering) names all three
as HARD PREDECESSORS and its own How-to-test explicitly wants "confirm reuse of 3496/3498/3500" -
since 3496 and 3500 don't exist as code to reuse, building 3528 now would either duplicate their
scope (guaranteed merge conflict when they land) or produce a standalone implementation the
review criterion can't pass. Blocked per the standard upstream-dependency short-circuit rather than
built standalone the way 3498 was (3498 could stand alone because its own How-to-test only needed
a *hand-built* proposal, not the real pipeline/log).

**Lesson for whoever picks this epic up next:** 3496 has no predecessor within the epic (confirmed
in the addendum above) and is the correct next build target - it unblocks 3500 and 3528 (and lets
3498's PR #34 finally be tested against a real proposal instead of a hand-built one). Don't
re-derive this each time a sibling task in the epic gets dispatched while 3496 is still open;
check this note's own "as of" date first and re-verify live rather than trusting it forever.

## Addendum (2026-09-17, task 3500 TODO dispatch - shipped, PR #35)

3500 (move-log/undo/collision-handling) is no longer "zero code" - `FileOrganizerExecutionService`
+ `FileOrganizerLogStore` + `QuarantineSweeperService` + `OrganizerCli` + the epic's first test
project (`JengoDesktop.Host.Tests`, built independently from 3498's own unmerged scaffold - expect
a `.slnx`/csproj merge conflict when both land, keep one scaffold not two) all shipped on PR #35,
branch `task/3500-organizer-execution-log`, base `develop`. Built standalone per its own
predecessor note - does NOT implement 3498's `IOrganizerActionExecutor` interface (that only
exists on 3498's own unmerged branch); defines its own richer `IFileOrganizerExecutor` contract
instead (batch id + approved-by travel with every call). **Still open for whoever lands 3496/3498
next:** wire `IOrganizerActionExecutor.Move/Delete` into this engine via a small adapter (replacing
the current `PendingOrganizerActionExecutor` log-only stub) - not a rewrite, just a call-through.
3496 (scan pipeline) is still the only piece of the epic with zero code as of this addendum. See
[[jengo-desktop-file-organizer-execution-engine-3500-testability-and-path-canon]] for the concrete
engineering decisions made while building it (quarantine-vs-Recycle-Bin, single-drive-host
cross-volume test seam, a real path-canonicalization bug found and fixed).

## Addendum (2026-09-17, task 3496 TODO dispatch - shipped, PR #36)

3496 (the epic root - scan/classify/propose pipeline) now has code too: `OrganizerService`
(`ScanAsync` + `BuildProposal`/`ScanAndProposeAsync`), `IFileClassifier` + `DefaultFileClassifier`
(first-match-wins extension/regex, 7 categories + an "Other" catch-all), and
`OrganizerScanModels.cs` (`OrganizerFileRecord`/`OrganizerCategoryProposal`/
`OrganizerScanProposal`), plus 2 new SettingsStore fields (`OrganizerSourceFolders`,
`OrganizerTargetRoot`) and `GET /api/organizer/{folders,scan}`. Shipped on PR #36, branch
`task/3496-organizer-service`, base `develop`, built standalone with its own independent
`JengoDesktop.Host.Tests` scaffold (a **third** independent copy - 3498's PR #34 and 3500's PR
#35 each already added one too; whoever merges last on develop will hit the `.slnx`/csproj
collision the 3500 addendum above already flagged, now three-way instead of two-way).

**Deliberate naming choice worth reusing elsewhere in this epic (and in any other
multi-branch-same-domain situation):** 3498's unmerged `OrganizerModels.cs` already defines
`OrganizerProposal`/`OrganizerBlock`/`OrganizerFileEntry` for the same "categorized files to
move, with delete-candidates" concept 3496 needed to produce. Rather than reusing those exact
names (which would only compile by accident of never having both branches merged at once) or
trying to guess 3498's eventual shape, 3496 used **deliberately distinct type names**
(`OrganizerScanProposal`/`OrganizerCategoryProposal`/`OrganizerFileRecord`, plus a different
file name `OrganizerScanModels.cs`) even though the field shapes are conceptually close. This
turns an inevitable reconciliation into a visible, named design decision for whoever lands the
second/third PR ("which of these two/three proposal shapes does the approval flow actually
consume?") instead of a silent type-collision compile error that looks like an accident. The
general lesson: when building a task known in advance to overlap conceptually with an
already-shipped-but-unmerged sibling PR (per this epic's own predecessor-chain notes), don't
try to match the sibling's exact type/file names from reading its diff alone - pick clearly
distinct names and flag the expected reconciliation explicitly in the PR body instead.

Verified: `dotnet build` clean (0 errors), `dotnet test` 14/14 passing (hash/metadata
recording, category grouping, a hash-duplicate pair correctly flagged with only the newer copy
proposed for deletion - never by filename, an unrecognized extension falling back to "Other",
and a before/after directory-listing assertion proving the scan never moves/deletes anything).
Live-ran the Host against a scratch folder and hit `GET /api/organizer/scan` directly - JSON
proposal matched the unit-test expectations exactly, source files untouched afterward, and the
new settings fields' preserve-on-blank-POST guard held under a simulated settings-form save.

All 6 original epic tasks (3496-3501) plus the 7th sibling (3528) now have real, if
unreconciled, code somewhere - 3496/3498/3500 each on their own open PR (#36/#34/#35), none
merged yet. Whoever picks up the epic next should expect a 3-way merge/reconciliation pass
across these three PRs' overlapping model types before 3497/3499/3501/3528 can build on a
single, unified shape.

## Addendum (2026-09-17, task 3497 TODO dispatch - shipped, PR #37)

3497 (rule-based classification engine + LLM fallback) shipped on PR #37, branch
`task/3497-file-classification-engine`, base `develop`, built standalone with its own
`RuleBasedFileClassifier`/`FileClassificationEngine`/`ClassificationRule` types (distinct from
3496's own placeholder `IFileClassifier`/`DefaultFileClassifier`, per the naming convention this
doc already recommends) plus a default JSON ruleset shipped as an embedded resource. This is the
**third** independent `JengoDesktop.Host.Tests` scaffold added by an open PR in this epic
(3498's #34 and 3496's #36 each already added one) - same `.slnx`/csproj collision expected on
merge, now three-way as previously flagged, now confirmed a third time.

Found and fixed a real regex bug while writing the required factuur/facturen unit test:
`\bfactuur\b` does not match `Factuur_2024.pdf` because `\b` treats `_` as a word character (no
boundary between a letter and an adjacent underscore/digit) - every keyword rule in the default
ruleset now uses a letter-based lookaround boundary instead. Full writeup:
[[regex-word-boundary-underscore-filename-matching-3497]]. Worth checking for on 3499's own
keyword-matching surface if it turns out to have one.

Verified: `dotnet build JengoDesktop.slnx` clean, `dotnet test` 16/16 passing (rule ordering
against the default ruleset, Windows paths with `[]`/`(1)`/non-ASCII, LLM fallback never firing
once a rule matched and only ever receiving filename+metadata). Manual scratch-folder check:
one file per category, every file landed in the expected bucket.

3496 (scan pipeline, PR #36) remains the correct next merge target per this doc's own prior
addendum - once it lands, whoever reconciles it will need to decide whether `OrganizerService`
calls into this PR's `FileClassificationEngine` directly or keeps going through 3496's own
`IFileClassifier` interface with this engine as the concrete implementation behind it (left as
an open implementation choice per 3497's own refinement comment).

## Addendum (2026-09-17, task 3500 REVIEW dispatch - PR #35 merged, first predicted collision confirmed and resolved)

3497 (PR #37) merged to develop first, minutes before this review session started. PR #35
(3500) was still open and had gone `behind_by":1` on `develop` as a result - the FIRST of the
epic's repeatedly-predicted 3/4-way `JengoDesktop.Host.Tests.csproj` scaffold collisions
actually materialized (add/add conflict, git flagged only that one file). Resolution used:
`git merge origin/develop --no-edit` in the task-named worktree, then hand-combine the two
`<PropertyGroup>`/`<ItemGroup>` blocks as a superset - kept whichever side had the newer package
pin for each dependency, kept `IsTestProject>true` (from develop's side) AND the
`FrameworkReference Include="Microsoft.AspNetCore.App"` + `coverlet.collector` +
`<Using Include="Xunit" />` (from this PR's side, needed because some of its tests use
`IConfiguration`/`ILogger<T>` directly). Rebuilt + reran the full suite post-merge (never trust
the pre-merge pass count): 40/40 (24 from 3500 + 16 from 3497), zero further conflicts anywhere
else in the tree - confirms the epic's own "use deliberately distinct type/namespace names"
convention (documented in the 3496 addendum above) did its job: only the shared scaffold file
collided, none of the actual C# types did, despite four independent branches each adding files
under `src/JengoDesktop.Host.Tests/`.

Also did a live end-to-end round-trip against the merged code (not just the unit tests) since a
merge conflict had just been hand-resolved in the exact file gating whether the test project
even builds: ran the compiled Host on a scratch port + scratch `DataDir`, and over curl drove
move-with-forced-collision (confirmed original file untouched, moved file got the `~1` suffix),
delete (confirmed quarantined not hard-deleted, 30-day TTL set), CSV export, then both
entry-level and batch-level undo (confirmed byte-identical restore via `diff`) - then confirmed
the CLI (`JengoDesktop.Host.exe organizer log`) reads back the exact same entries the web API
had just written, proving CLI and web UI share one on-disk store as the task required. PR #35
merged clean (squash, base `develop`, no stacked-PR risk - checked no other open PR's
`baseRefName` pointed at `task/3500-organizer-execution-log` first).

Lesson for whoever reviews 3496/3498/3499 next: expect the SAME csproj collision again (each
still carries its own independent scaffold) - the fix is mechanical (superset-merge the two
`<PropertyGroup>`/`<ItemGroup>` blocks, don't just pick one side), takes under a minute once you
know the shape, and is not a reason to send a PR back to `todo`.

## Addendum (2026-09-17, task 3499 TODO dispatch - shipped, PR #38)

3499 (background mode - folder watcher + periodic sweep) shipped on PR #38, branch
`task/3499-organizer-background-watcher`, base `develop`. Confirmed live via `gh pr view`
before starting: 3496 (PR #36) and 3498 (PR #34), both named as this task's own HARD
PREDECESSORS, are STILL open/unmerged as of this session - so 3499 followed the same
standalone-build convention as every other sibling in this epic: `FileOrganizerWatchService`
(BackgroundService, one `FileSystemWatcher` per source folder via `FileStabilityTracker` for
debounce), `OrganizerWatchBatchEngine` (count/days threshold + quiet hours + auto-move
routing, pure/unit-tested), `OrganizerWatchStore` (config+pending-state JSON persistence),
and two seam interfaces - `IOrganizerBatchTrigger` (default: JSONL audit log, standing in for
3498's real `OrganizerApprovalService`/`POST /api/organizer/proposals`) and
`IOrganizerAutoMoveExecutor` (default: logging stub, standing in for 3500's real
`IFileOrganizerExecutor`) - both to be swapped for real calls once those PRs land. Uses its
own distinct type names again (`OrganizerWatchBatch`/`OrganizerAutoMoveRule`/
`OrganizerWatchFolderConfig`), same reconciliation-is-follow-up-work convention this doc has
recommended since the 3496 addendum above.

This is the **4th** independent `JengoDesktop.Host.Tests` scaffold added by an open PR in
this epic (3498's #34, 3496's #36, and 3497's #37 each already added one) - the `.slnx`/csproj
collision this doc has flagged three times already is now four-way. Whoever reconciles the
epic should treat "merge the test project scaffolds into one" as its own explicit first step,
not something to improvise mid-merge.

A lightweight, extension-based `OrganizerWatchCategorizer` (Images/Documents/Archives/
Installers/Video/Audio/Other buckets) was added purely so 3499's own opt-in auto-move feature
had *something* to match against — it is explicitly NOT meant to compete with 3497's real
`FileClassificationEngine`; once 3497 lands, auto-move rule matching should be re-pointed at
the real classifier's category output (the rule schema itself, a plain `Category` string, does
not need to change).

Verified: `dotnet build JengoDesktop.slnx` clean, `dotnet test` 18/18 passing (debounce/
threshold/quiet-hours/auto-move unit tests plus real scratch-folder integration tests against
a live `FileSystemWatcher`). Also live-ran the compiled Host against a throwaway scratch
folder outside any test runner: a growing file stayed un-batched until its size stopped
changing, a second already-stable file crossed the configured count threshold and fired
exactly one grouped JSONL notification, a `.crdownload` file was ignored until renamed to its
final name, and killing + restarting the host process reloaded the exact same config and
still-pending file from `organizer-watch.json` on disk. Playwright confirmed the new
Organizer tab (a new tab added by this PR, since 3498's own unmerged Organizer tab doesn't
exist on `develop` yet) renders live per-folder watcher/sweep status.

## Addendum (2026-09-17, task 3501 TODO dispatch - shipped, PR #40)

3501 (duplicate + sensitive-file detection) shipped on PR #40, branch
`task/3501-file-organizer-detection`, base `develop`. Confirmed live before starting: 3497
(PR #37) had just merged to develop (moments before this session's `git worktree add`, timestamp
`2026-09-17T08:53:57Z` - a concurrent session finishing it in real time); 3496 (hard predecessor,
PR #36) and 3498 were still open/unmerged. Same standalone-build convention as every sibling:
`src/JengoDesktop.Host/FileOrganizerDetection/` with its own `DetectableFile`/`DuplicateGroup`/
`SensitiveFileFinding` types, no dependency on 3496's `OrganizerFileRecord` or 3498's
`OrganizerModels.cs` shapes.

**Develop's `JengoDesktop.Host.Tests.csproj` (post-3497-merge) does NOT have the global
`<Using Include="Xunit" />`** that 3496's own copy had and that 3500's PR #35 re-added during
its own merge-conflict resolution (see the 3500 REVIEW addendum above) - that fix lives only on
3500's still-open branch, not on develop. Every new test file added directly against current
develop needs an explicit `using Xunit;` (confirmed: omitting it produces `CS0246: FactAttribute
could not be found` etc. across every `[Fact]`/`[Theory]`). Check the live csproj on whatever
branch you're actually building from rather than assuming any prior addendum's fix already
landed - it may only exist on a sibling's unmerged PR.

**Testing technique worth reusing elsewhere in this epic:** the task's own review criterion
("hashing never crosses size groups") is an algorithmic *optimization* claim, not just an output
-shape claim - a detector that hashes every file up front and only groups by size afterward
would produce the identical DuplicateGroup output for every normal test case while completely
failing the actual requirement. Made it machine-checkable by injecting the hash step as
`IFileHasher` and using a call-counting fake in tests to assert zero hash calls for any
size-group with only one member, and exactly one call per member for a size-group with 2+ -
proves the optimization actually happens, not just that the final grouping looks right. Same
technique would apply to 3528's "fast-enumeration requirement" if that ever needs a similar
machine-checkable optimization proof.

Verified: `dotnet build JengoDesktop.slnx` clean, `dotnet test` 40/40 passing (24 new: size-group
isolation via the hasher-call-count spy, same-size/different-hash non-match, same-size/same-hash
grouping with copy-name/oldest keep-selection, a 3-way duplicate group, 9 sensitive name/extension
patterns including the ASP.NET DataProtection `key-<guid>.xml` pattern from the task's own
2026-09-16 comment thread, content-scan opt-in/opt-out and skip-when-name-already-matched, and
the sensitive-section-always-first proposal rendering including a file that is both sensitive and
a duplicate appearing in both sections independently). This is the **5th** independent
`JengoDesktop.Host.Tests` scaffold-adjacent PR in this epic (test files added to the project, not
a new scaffold this time since 3497's merge already established one on develop) - no `.slnx`/
csproj collision expected from this PR specifically, only new test/source files.

All 6 original epic tasks (3496-3501) now have real code; only 3496 and 3498 remain unmerged as
of this addendum. Whoever lands 3496 next should wire `DuplicateFileDetector`/
`SensitiveFileDetector`/`DetectionReportBuilder` into `OrganizerService`'s output (replacing its
own inline hash-only, no-size-grouping duplicate logic in `BuildProposal`) and map
`SensitiveFileFinding` into 3498's `OrganizerSensitiveFinding` shape.
