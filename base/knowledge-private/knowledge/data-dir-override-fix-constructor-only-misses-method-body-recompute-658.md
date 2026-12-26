# A "route this class through the config override" fix can still miss call sites inside method bodies, not just the constructor

**Task:** JengoWork 658 (jengo-desktop, PR #16, `<github-org>/jengo-desktop`)

## Pattern

When a review names classes that bypass a new config-driven override (e.g. "RepairEngine and
AiRepairService still call `Environment.SpecialFolder.LocalApplicationData` directly, fix their
constructors to take `IConfiguration` and call `DataDirectory.Resolve(config)` like the other
six"), grepping for the hardcoded API call and fixing every constructor hit is not sufficient.
The same class can independently recompute the same real path a second time inside a *method
body* (not just the constructor) — most often in code that only runs conditionally (a snapshot/
backup step before a repair, an on-demand recovery path) rather than at construction time. A
constructor-only fix compiles clean, passes a naive review, and even survives a live smoke test
that only exercises startup — but the method-body call site still writes to the real shared
folder the moment its actual runtime trigger fires.

Confirmed in `RepairEngine.cs` and `AiRepairService.cs`: both classes had the constructor-level
bug the review named (their constructors built `_backupDir`/`_auditPath` off the real AppData
path), AND a second, independent recomputation inside `RunRepairAsync`/`Snapshot` (the pre-repair
file-backup step) that rebuilt `Environment.SpecialFolder.LocalApplicationData` from scratch
instead of reusing whatever the constructor had already resolved.

## Fix pattern

After fixing the constructor to resolve the override once, **store the resolved base directory
in a field** (`_dataDir`) instead of only deriving `_backupDir`/`_auditPath` from it. Then grep
the whole file (not just the constructor) for the original hardcoded API call — every other hit
should read from `_dataDir`, never recompute the path independently. This makes a second
occurrence structurally return the field, not a second live-diverging computation.

## Generalizable check

Before considering a "route through override" fix complete, run
`grep -n "<the original hardcoded API call>" <the whole file>` post-fix, not just post-diff on
the constructor. Zero hits outside the shared resolver helper's own fallback branch is the bar —
not "the constructor no longer calls it directly."

See [[jengowork-status-gate]] and the general worktree/verification-gate conventions in
`jengo-system-private/CLAUDE.md`.
