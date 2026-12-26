---
title: JCW commercial control-plane epic (3629) letter-graph resolves to board-31 task IDs; task N/3643 blocked on M/3642
source: JengoWork task 3643 (Jengo Cloud Workspace, board 31), TODO dispatch
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-workspace, jengo-cloud-plane, dependency-resolution, upstream-blocker, board-31]
relevance_to_jengo: every task in this epic (A-R) carries the SAME compact dependency comment; resolving it correctly, and knowing which letters are genuinely unimplemented, saves every future session in the series a repeat investigation.
---

# JCW control-plane epic 3629: letter-graph -> task ID map, and a confirmed real blocker

## Core Claims

1. Every task under epic 3629 ("[Besturingsvlak] EPIC: commercieel besturingsvlak Jengo Cloud
   Workspace", board 31) carries the identical single comment: a compact letter-graph of
   dependencies ("A->B->{C,D}; ... N na M+F; ...") with NO entries in the formal `dependencies`
   array. The graph only resolves via task NAME, not ID — this is the PROSE-DECLARED
   PREDECESSOR pattern already documented in the standing TODO-dispatch prompt, but this is its
   first confirmed hit on this specific epic.
2. Letter -> task ID map (board 31, GET /list/31/task, confirmed 2026-09-19):
   A=3630 B=3631 C=3632 D=3633 E=3634 F=3635 G=3636 H=3637 I=3638 J=3639 K=3640 L=3641 M=3642
   N=3643 O=3644 P=3645 Q=3646 R=3647. Resolve by grepping task names for
   `[Besturingsvlak] <letter>:` — the letters are literally embedded in each task's title.
3. As of 2026-09-19: A/B/C/D/E are `testing`; F/G/P are `review` (real PRs, code shipped);
   H/I/J/K/L/M/N/O/Q are `todo` (untouched); R is `blocked` (final clean-room E2E, waiting on
   everything else).
4. Task N (3643, usage/kosten-UI) declares deps M+F. F (3635, portal-shell) is `review` but
   ALREADY LIVE (https://<dev-host>/plane/app/, "Gebruik" tab exists) — counts
   as a satisfied upstream per the terminal-success definition (review/testing/done/closed).
   M (3642, pricing engine/rate cards) is genuinely untouched: zero pricing/rate-card
   endpoints anywhere in `jengo-cloud-plane/CloudPlane.Api/Program.cs`, and
   `UsageLedgerEntry.CustomerChargeCents` / `Charge.AmountCents` (Models/Domain.cs:199-244)
   are never written anywhere in the codebase (grep-clean, confirmed via `git log`/`grep -r`
   across the whole repo, no open/merged PR touches them either).
5. The domain SCHEMA for the whole usage/cost pipeline (UsageEvent, UsageLedgerEntry, RateCard,
   Charge) already exists — it shipped as part of task B (3631, domain+tenancy-backbone,
   commit ccce00d, "14 entiteiten") — but no code populates or reads it yet. A task whose own
   DoD needs real cost data should NOT be fooled by the schema's presence into thinking the
   pipeline is partially built; check for actual ingest/compute code (Program.cs endpoints,
   background jobs), not just DbSet declarations.

## Key Relations

- N depends on M (compute) and F (UI shell), not on K/L directly — but M itself depends on L
  which depends on K, so if M is `todo`, K and L are almost certainly also unstarted (confirmed
  here: both were `todo` too). A session diagnosing N's blocker should check the FULL chain
  K->L->M, not just N's own declared M+F, to state the real remaining work accurately in the
  blocking comment.
- The portal-shell's "Gebruik" tab (`wwwroot/app/app.js:215-223`) is a deliberate placeholder:
  it shows only the entitlement allowance meter (from Plan/Subscription, no ledger) plus an
  explicit copy line that per-session detail awaits "de metering-koppeling" (K). This is
  evidence the placeholder was built with awareness that K/L/M weren't ready yet — not an
  oversight to route around.

## Implications for Jengo

- Any future TODO/REVIEW/REFINEMENT dispatch on H, I, J, K, L, O, or Q (all still `todo` as of
  this writing) should resolve its own letter-graph dependency the same way: pull
  `GET /list/31/task`, grep names for the `[Besturingsvlak] <letter>:` pattern, check each
  named predecessor's live status AND (for anything claiming `review`/`testing`) whether it's
  actually live/functional, not just formally staged.
- Don't assume a `review`-status predecessor is fully sufficient just because its status
  clears the terminal-success bar — as shown here, F/3635 is "done enough" for N to build its
  UI shell against, but a DIFFERENT task depending on F for something F's own live build
  doesn't yet cover would need the same live-functionality check this session did for M.
- K (3640), L (3641), M (3642) are the real bottleneck of this whole epic right now — nothing
  usage/cost-related (N, O's cost-facing parts, P's charge consumption beyond the boundary
  itself) can complete until they land. Worth flagging if a human asks "what's actually
  blocking the epic."

## Connections to Existing Knowledge

- General mechanism already documented in the standing jengo-agi TODO-dispatch prompt under
  "PROSE-DECLARED PREDECESSOR" and "UPSTREAM-DEPENDENCY SHORT-CIRCUIT" — this note is the
  epic-specific instantiation + a durable map so future sessions don't re-derive it from
  scratch.

## Actionable Takeaways

- When picking up any board-31 `[Besturingsvlak] <letter>:` task, use the letter map above
  directly instead of re-fetching `/list/31/task` (re-verify current status live, but skip the
  name-to-ID resolution work).
- Task 3643 (N) was set to `blocked` this session; revisit once M (3642) ships real rate-card
  code (which itself needs L/3641 and K/3640 first).

## Update 2026-09-19 — L (3641) confirmed blocked too, independently

A concurrent same-day TODO dispatch on task 3641 (L, interne-kostprijsberekening) reached the
identical conclusion via its own grep, before reading this doc: K (3640) is `todo`, zero
worktree/PR/commit anywhere for it, and the only code anywhere touching `UsageEvents` is a
single read-only `SumAsync(e => e.BillableSeconds)` query in `EntitlementService.cs` (task D's
entitlement-check scope, not K's ingest scope) — confirmed via
`grep -rn "UsageEvent\|UsageLedger\|IntervalKey\|BillableSeconds"` across the whole
`jengo-cloud-plane` repo, three hits total: `AppDbContext.cs` (DbSet decl), `Domain.cs` (class
decl), `EntitlementService.cs` (the one read). Task 3641 set to `blocked` with a comment citing
this evidence. This is the third same-day independent confirmation of the schema-vs-logic gap
(alongside M/3642 and N/3643) — the K→L→M chain is now confirmed blocked end-to-end, not just
suspected.

## Update 2026-09-19 — F (3635) itself had a real gap: a whole named core screen missing

A REVIEW dispatch on F (3635, portal-shell) — the task this doc's own point 4 above cited as
"done enough" and "ALREADY LIVE" for N to build against — found that F's own shipped PRs
(#1-#3, `jengo-cloud-plane`) never built a "Sessions" tab at all: no sidebar item in
`wwwroot/app/index.html`, no `render()` branch in `app.js`. The task's own "Solution" text
names five core screens (Dashboard/Workspaces/**Sessions**/Usage/Account); only four shipped.
This directly contradicts the task's own Done-when ("ingelogde gebruiker navigeert alle
kernschermen") — not a nitpick, a literally-named screen with zero navigation entry point.

**The signal that led here: `implementation_confidence: 8`.** A single-digit confidence score
on a `review`-status task with real, merged, tested PRs is itself worth treating as a strong
prior that the implementer knows something is incomplete, distinct from and prior to reading
any code — it's what prompted grepping the shipped tab list against the task's own literal
"Solution" prose word-for-word, rather than just checking "does the merged code do what its own
comments claim." A pre-implementation comment on the SAME task (14269) had explicitly disclosed
the intended shape: "sessions/usage tonen de lege-staat totdat K landt" (both tabs exist, with
an honest empty-state, until K/3640 lands) — the delivered code built that pattern for Usage
("Gedetailleerd gebruiksinzicht per sessie volgt zodra de metering-koppeling live is.") but
silently dropped it for Sessions entirely, with the final delivery comment (14277) never
flagging the change from the disclosed plan.

**Also confirmed while investigating:** the execution plane (`jengo-cloud-workspace`,
`portal/server.js:966`) already exposes `GET /api/sessions`, scoped to the calling IAM user's
own terminal sessions — a genuinely existing API per the epic's own "Execution plane alleen
orkestreren via bestaande API's" mandate. Wiring F's Sessions tab to THAT live per-user data
(rather than K's billing-ledger) was judged out of scope for a review-time fix, since it needs
either cross-app service-credential plumbing or shared-cookie SSO the codebase doesn't have yet
— the pragmatic, minimal fix was the same disclosed-and-approved empty-state pattern already
proven for Usage, not a bigger integration. Fixed directly (not bounced to `todo`) via PR #11
(tab) + PR #12 (repo's first `AGENT_PROGRESS.md`), merged, task moved `review` → `testing`.

**Generalized takeaway:** a `review`-status task with real merged PRs and a suspiciously low
`implementation_confidence` (single digits, not just "below 50") deserves a literal-text diff of
the task's own named deliverables against what actually shipped, even when a sibling task
(here, N/3643) had already treated it as sufficient for ITS OWN narrower purpose. "Good enough
for a downstream consumer's UI shell" and "meets this task's own literal Done-when" are
different bars — this doc's own point at line 62-65 above already predicted exactly this shape
of gap for a *different* downstream task; it just hadn't yet been checked against F's own
Done-when directly.

## Update 2026-09-19 — Q (3646) confirmed blocked on H, a RANGE dependency ("B..I")

Task Q (3646, tenant-isolation security-acceptance test matrix) declares `Q na B..I` — a range,
not a single letter or a short list — meaning all of B/C/D/E/F/G/H/I (3631-3638) must be
terminal-success (review/testing/done/closed) before Q's own Done-when ("volledige aanvalsmatrix
groen") is even meetable. Live check (2026-09-19): B/D/E/F testing, C/G/I review — but H (3637,
Own Machine dedicated-tenant onboarding) is `todo`. A worktree already exists
(`jengo-cloud-plane-3637`) with an open PR (#14) — but `git log` on that branch showed only one
commit, `wip(3637): plan for Own Machine dedicated-tenant onboarding` — a bootstrap placeholder
per the "OPEN A DRAFT PR IMMEDIATELY" protocol, not real implementation. This is NOT the
REAL-PR-SMALL-GAP exception (no CHANGES REQUESTED review, no concrete small remaining item) —
it's genuinely unstarted work.

**Why H specifically matters for Q's test matrix:** H's own Done-when is "een node levert;
klantcontrols (status/health/start/stop/workspace/sessies/usage/kosten)" — i.e. H is what
introduces the "node" dimension of tenant isolation (Q's attack matrix explicitly lists
"workspace/sessie/node/usage/charges"). Until H ships real lifecycle-control endpoints, there is
no node-scoped surface to write an automated tenant-A-vs-B isolation test against — the range
dependency isn't bureaucratic, it's a genuine structural precondition for this specific task.

**Updated letter-status map (2026-09-19, later in the day than the K/L/M/F checks above):**
A/B/D/E/F testing; C/G/I/P review; H/J/K/L/M/N/O/Q todo/blocked; R blocked. H joins K/L/M as a
confirmed real (not just formally-`todo`) gap — four of eighteen lettered tasks are genuinely
unstarted implementation, not just unadvanced status.

**Takeaway for any future range-dependency task in this epic** (only Q used a range at the time
of writing, but the pattern will recur): resolve EVERY letter in the range via the map above, not
just the ones that feel most relevant to the task's own prose — a task can look worst-blocked on
the letter that maps to its most-discussed feature (here, I/organizations would have been the
intuitive guess) while the ACTUAL blocker is a less-obvious range member (H) that a narrower read
would have skipped past.
