# IAM access-request quorum + self-approval (task 4711, PR #160)

- Bug: `ApproveAsync` only did `ApprovalsReceived++`, so one approver could satisfy a quorum of 2; nothing compared approver with requester (SuperAdmin always passed `VerifyApproverAuthorizationAsync`).
- Fix: `ApprovalVote` rows, unique (step, user); self check is the FIRST line of the one shared authorization helper (covers approve and deny); counter kept for in-flight steps; the last recorded `DecidedByUserId` of an old step counts as already voted. Race on the unique index is mapped to the same 400 (in-memory EF cannot enforce unique indexes, so that path is untested).
- Migration trap: `20260926120000_AddAllowedRedirectUrisToIdentityProvider` has no [Migration]/[DbContext] attributes and no Designer, so EF does not discover it (`dotnet ef migrations script` says "not found"). New migrations should carry the attributes on the class; verify with `dotnet ef migrations script <prev-discovered> <new> --no-build`.
- Tip: `.ConfigureWarnings(...)` is not needed for this flow; ApproveAsync uses no transaction.
- Related: [[iam-system-delegation-sod-authority-4712-delegation-is-authority-transfer-check-delegator-holdings-wildcard-cover-expired-roles]] (same SoD theme).
