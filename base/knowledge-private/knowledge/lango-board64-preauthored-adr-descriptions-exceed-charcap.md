---
name: lango-board64-preauthored-adr-descriptions-exceed-charcap
description: Lango (JengoWork board 64) backlog tickets are pre-authored from ADRs with value/effort/intent_confidence already set, but the description text routinely exceeds the 2485-char refinement hard cap and needs trimming, not rewriting
metadata:
  type: project
---

Task 3138 (Lango board 64, "Implement break-glass...") was the first Lango backlog task this
session refined. Findings that will recur across the other ~9 backlog tasks on this same board
(3136, 3148, 3142, 3147, 3135, 3141, 3137, 3146 at time of writing):

1. **Descriptions are pre-authored to already match the Definition-of-Ready template**
   (Problem/Solution/Done-when/How-to-test/How-to-review/Technical notes), almost word-for-word
   derived from the project's own ADRs (`docs/adr/000N-*.md` in `C:\projects\lango`). This is a
   genuinely well-run repo — every architectural decision has a numbered, Accepted ADR, and the
   backlog task text is largely a restatement of one ADR's Decision/Consequences sections. Do not
   assume "well-formed already" means "nothing to do" — see point 2.

2. **The pre-authored description reliably exceeds the 2485-character hard cap.** Task 3138's
   original description was 4119 characters, 65% over. `value`/`effort`/`intent_confidence` were
   ALSO already non-null at backlog stage with zero comments — same shape as task 3148, see
   [[backlog-task-fully-scored-but-never-transitioned-3148]] for the fuller writeup of that
   pattern (now updated with this task's confirmation that it's board-wide seeding, not a stalled
   prior refinement). Practical rule either way: leave `value`/`effort` alone (IDEMPOTENCY — don't
   overwrite an already-set value), but still set `intent_confidence` to your own honest number —
   a pre-set score is not evidence of a real prior judgment call.

3. **Trimming a dense, already-correct ADR-derived description to fit the cap takes real
   iteration** — cutting adjectives and connector words rarely gets there in one pass; expect
   5-10 rounds of `python -c "print(len(desc))"` shrinking ~50-150 chars at a time. Do not cut
   Done-when checkboxes to hit the cap (they map 1:1 to ADR-named properties/invariants and are
   load-bearing) — compress prose, not acceptance criteria.

4. **Cross-task dependencies on this board are usually conditional, not hard predecessors.**
   Task 3138's Done-when item "close an episode by killing every session via
   `SshSessionSupervisor.KillByLeaseAsync`" looked at first like it might hard-block on task 3146
   (interactive terminating SSH, `ISshServerHost`, confirmed genuinely unimplemented — only
   non-interactive forced commands currently register as killable sessions). It doesn't actually
   block, because the existing forced-command path already satisfies "killable via
   `KillByLeaseAsync`" today; 3146 only becomes relevant if the break-glass design specifically
   chooses an interactive shell. Named it as a Technical-notes consideration for the implementer
   to resolve during design, not a `HARD PREDECESSORS` gate and not a reason for `needs input` —
   consistent with [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]].

Repo layout for reference: `src/Lango.Core|Policy|Federation|Api|Enforcement|Proxy.Http|Proxy.Ssh|Broker`,
audit write path is `IAuditSink`/`AuditStore` (EF Core, admin-reachable) with `FileAuditSink` as
the existing durable-local-sink pattern; `admin-ui` is the React console. Board 64 = JengoWork,
GitHub repo per project config is under `<github-org>`.

**Inconsistent precedent on touching value/effort:** the session that refined sibling task 3141
on this same board explicitly revised `effort` (5→8) on its own judgment, not just
`intent_confidence`. That's a looser reading of the IDEMPOTENCY rule than this task followed
(which left `value`/`effort` untouched since they were already non-null and no 422 named them).
Worth reconciling across the board rather than each session picking independently — flagged, not
resolved, here.

**Task 3137 confirms two more recurring shapes:**

5. **A predecessor named only in loose prose ("Depends on the deployment task") is real and
   must be made explicit.** 3137's pre-seeded Technical notes said this without naming an ID.
   Cross-referencing the board task list found it: task 3135 ("Deploy Lango to the development
   server..."), itself still `backlog` at refinement time. Per the standing HARD PREDECESSORS
   convention, this was added as an explicit `HARD PREDECESSOR: task 3135` line plus the first
   Done-when checkbox — not a `needs input` trigger, since it's sequencing, not a judgment call.

6. **Verifying a pre-seeded spec against the actual code can surface a real capability gap the
   ADR prose glossed over.** 3137's How-to-test and last Done-when item both assume a
   "replay-against-history" endpoint that runs a policy set over the whole recorded audit
   window. The only simulation code that exists, `PolicySimulationService.SimulateAsync` in
   `src/Lango.Api/Services/PolicySimulationService.cs` (routed via `POST /simulate` in
   `PolicyEndpoints.cs`), takes a single `SimulateRequest(TargetId, Action)` and evaluates one
   hypothetical request — there is no bulk-over-audit-log replay today. This is new work implied
   by the task, not a rename of something that exists; flagged in 3137's Technical notes so the
   implementer doesn't discover it mid-build. Worth checking for the same gap on any other
   board-64 task whose spec assumes audit-log replay or bulk simulation (e.g. task 3149's
   dashboard aggregate endpoint touches the same audit table).

   Separately confirmed accurate: `AuditRecord` (`src/Lango.Core/AuditRecord.cs`) already carries
   `ActorClaims` (the canonical claim snapshot) and `DelegationChain` fields, so the audit-log
   Done-when claims in these pre-seeded specs do hold up against the code as written.

**The pre-authored text can also misstate its cited ADR's actual scope, not just run long.** Task
3147 narrowed ADR 0023's "precondition for onboarding any external tenant" down to
"precondition for enforcement" in its own Technical notes — wrong per the ADR text itself. See
[[lango-3147-adr-misread-hardened-host-gates-onboarding-not-just-enforcement]] — always re-read
the cited ADR file, don't trust the paraphrase, especially when it narrows a stated precondition.

7. **The pre-authored text can misstate live infra state, not just code or ADR scope.** Task 3135
   ("Deploy Lango to the development server...") opened with "Lango ... has never run anywhere.
   Nothing is deployed" — false. A live check (`Get-ScheduledTask`, `netstat`, a `curl` against
   the health endpoint, and `C:\ops\watchdog\services.json`) found Lango.Api already running via
   a boot-triggered scheduled task, already watchdog-registered, health green — apparently stood
   up by someone without ever touching the ClickUp ticket (zero comments). Rewrote the description
   around the real remaining gap (HTTPS on a named hostname, a Phase-1 UI banner, an actual reboot
   test) and revised `effort` down 5→3 to match. Full writeup:
   [[lango-3135-preauthored-premise-stale-live-infra-check]] — the generalizable rule is to run
   the cheap live-infra checks before trusting an infra-state claim in a pre-authored spec,
   the same way point 6 above says to verify a code-capability claim against the actual code.

**A Done-when item can reference a sibling predecessor by description only ("the redirection
task"), not by ID — resolve it by grepping the board's own task list, not by guessing or bouncing
to `needs input`.** Task 3146 ("Implement terminating SSH...") had a Done-when clause reading
"reusing the same decomposition path as the forced command (which means the redirection task
should land first, or this inherits its fail-open)". `GET /api/v2/list/64/task` and matching
against the ADR 0018 gap it describes ("redirections... are not modelled") found task 3139,
titled "Model redirections and here-docs in the SSH command parser, which currently fails open" —
already `refined`, not yet built. Rewrote the parenthetical as an explicit `HARD PREDECESSOR: task
3139` line per [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]],
same resolution 3147 used. Also confirmed on this task: the description was 3064 chars (23% over
cap, same shape as 3138/3147), trimmed to 2437 without cutting any Done-when item; the
`description`+`value`+`effort` PUT did **not** auto-advance status to `refined` by itself this
time (contrast the JengoWork server note's own task-392 example) — a separate `{"status":
"refined"}` PUT was still needed. value/effort (21/13) were already non-null and left untouched;
intent_confidence moved 82→88 after independently verifying every code/ADR reference cited in the
task (ISshServerHost, ForcedCommandPep, SshSessionPep, SshCommandLine, AsciicastRecorder,
SshSessionSupervisor all confirmed to exist and match the description).
