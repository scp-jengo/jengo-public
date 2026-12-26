# Epic 3629 (commercial control plane) lives in a NEW repo `jengo-cloud-plane`, not `jengo-cloud-workspace`

Board 31 (JengoWork, "Jengo Cloud Workspace") now spans TWO separate GitHub repos, and
the split is easy to miss because both are tracked on the same board:

- `<github-org>/jengo-cloud-workspace` — the EXECUTION plane (provisioner, sessions, nodes,
  admin-API, core-distribution). This is the repo named in this project's own
  auto-assembled "KNOWN PROJECT CONTEXT" block.
- `<github-org>/jengo-cloud-plane` — created 2026-09-18, the COMMERCIAL control plane
  (landing, registration, tenancy, entitlements, metering, pricing, customer portal).
  This is where epic 3629's lettered task tree (A-R per the missiebrief) actually lands.
  See `jengo-knowledge-private/proposals/2026-09-jcw-commercial-control-plane/ARCHITECTURE.md`
  decision #1: "Nieuw repo `jengo-cloud-plane`" was an explicit architecture decision, not
  an accident or a stray fork.

Confirmed on task 3634 ("[Besturingsvlak] E: landingspagina + registratiefunnel"): the
task's own comments never link a PR at all (just "GELEVERD + LIVE" + a URL). A `gh pr
list --search 3634` against `jengo-cloud-workspace` correctly came back empty — the work
was never there. It shipped in `jengo-cloud-plane` PR #1 ("Verticale slice C+D+E+F:
registratie, entitlements, landing en portaal [3632-3635]"), released to `main` via PR #4,
and is live at https://<dev-host>/plane/.

**Why:** the epic's lettered tasks (A-R) get bundled into "vertical slice" PRs that cut
across several letters at once (PR #1 alone covers C+D+E+F) — same bundling convention
already documented for `jengo-cloud-workspace`'s `feature/foundation` PR, just recurring
in a second, newer repo few review sessions know exists yet.

**How to apply:** for ANY board-31 task whose title carries an epic-3629 letter code
(A-R) or whose description references "besturingsvlak"/"commercieel", check
`jengo-cloud-plane` FIRST for the PR (`gh pr list --repo <github-org>/jengo-cloud-plane
--state all`, or search by the bundled letter range in PR titles) before concluding "no
PR exists" from an empty search against `jengo-cloud-workspace`. The PAT needed to see this repo is stored in the vault (the ambient `GH_TOKEN` belongs to a different account and the keyring copy of the right one is dead — same gap as
[[jengo-live-meeting-branch-reconciliation-3747-supersede-misdirected-fix]]).

## Update 2026-09-19 (task 3631 review — the ROOT commit itself has no PR, not even a bundled one)

Task 3631 ("B: domein + tenancy-backbone") is the letter-B foundation slice — it is the
repo's own root commit (`ccce00d7`, 2026-09-17, 769 insertions, 14 files), committed
directly to `main` before any branch/PR existed to commit it to. This is a distinct case
from the "bundled vertical-slice PR" pattern above (PR #1 for C+D+E+F): letter B predates
even that first PR, so a `gh pr list --search 3631` correctly returns nothing and that is
not evidence of missing/lost work — check `git log --oneline main` for a commit message
tagged `[3631]` before concluding a no-PR review needs re-implementation from scratch. Every
task from #1 onward (3632+) DOES go through normal PR-flow, confirmed by 9 merged PRs by
2026-09-18 — B is a one-time exception, not a repo-wide convention.

Reviewed by independently cloning the repo (not just reading the commit diff) and running
`dotnet test`: all 14 domain entities present as specced, and `TenantScope` (`Data/
TenantScope.cs`) is THE single tenant-authorization choke point — deliberately modeled on
taskmanager's `BoardAccessExtensions` pattern (`CanReadTenantAsync`/`CanAdministerTenantAsync`/
`AccessibleTenantIds`, fail-closed 404 on non-membership, XOR personal-vs-org ownership). All
3 later stacked tasks (3632-3672, PRs #1-#9) that add new tenant-scoped endpoints correctly
route through this same helper rather than re-deriving their own check — the abstraction is
holding up in practice across a real multi-task history, which is worth confirming explicitly
on any future review in this repo before assuming a new endpoint respects tenant scoping.

**How to apply (addition):** when a board-31/epic-3629 task's own comment says "root-commit
X · bootstrap; vervolg via PR-flow" (or similarly implies direct-to-main), don't apply the
generic "no PR found → re-implement" fallback — clone the repo, checkout the cited commit SHA,
and review/verify it as ground truth exactly as the NO-PR-LINK GROUND-TRUTH VERIFICATION flow
prescribes for non-PR deliverables, just with a real commit SHA instead of a live DB/service
as the object of verification.
