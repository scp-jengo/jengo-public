---
name: lango-3135-preauthored-premise-stale-live-infra-check
description: Lango board-64 backlog task 3135 (deploy to dev server) had an ADR-derived description claiming "nothing is deployed, never run anywhere" that was already false — a live infra check found it running; refinement on infra/deploy tickets must verify the premise against the machine, not just trim/reformat the pre-authored text
metadata:
  type: project
---

Task 3135 ("Deploy Lango to the development server and put it under the service watchdog") is
the same board-wide pre-authored-from-ADR pattern documented in
[[lango-board64-preauthored-adr-descriptions-exceed-charcap]] — but this occurrence surfaced a
sharper trap than the char-cap issue that file covers.

**The pre-authored Problem statement was factually wrong, not just oversized.** It said "Lango is
complete enough to observe traffic ... but it has never run anywhere. Nothing is deployed." A
quick live check on the dev server (this orchestration host, see
[[dev-server-is-localhost]]) found:
- `Get-ScheduledTask -TaskName "Lango"` — a real scheduled task with a Boot Trigger, `State:
  Running`, action `start-lango.cmd` in `C:\deployed\lango\`.
- `netstat` showed `Lango.Api.exe` (PID resolved via `Get-CimInstance Win32_Process`) listening on
  `<ip-address>:5230`.
- `curl http://<ip-address>:5230/health/ready` → 200, `{"database":"ok",...}`.
- `C:\ops\watchdog\services.json` already had a `"name":"lango"` entry pointing at that exact
  health URL.

So roughly two-thirds of the task's original Done-when list was already true. Only the HTTPS/named
-hostname front door, an admin-UI Phase-1 posture banner, and an actual reboot test remained real
gaps. Refining the task as originally worded (a from-scratch deploy spec) would have cost the next
TODO-dispatch agent a wasted rediscovery cycle finding all of this out the hard way, and would have
left `effort` badly overstated (5, when the real remaining work is closer to 3).

**Why this happened:** these board-64 tickets are machine-authored from `docs/adr/*.md` at some
point in the past, and infra state moves on independently after that point — someone (human or a
different agent session) evidently stood up the scheduled task and watchdog entry without ever
touching this ClickUp task (zero comments, description untouched). A pre-authored *code-level*
claim can be checked by reading the repo; a pre-authored *infra-level* claim ("nothing is
deployed") can only be checked by touching the actual machine — reading the ADR alone would have
missed it entirely.

**Generalizable rule:** when a backlog/refinement task's description makes a deploy/infra-state
claim ("not running", "not registered", "no service exists yet") and the target host is this
orchestration host itself or one reachable from it, spend the ~5 cheap live checks (scheduled
task / service, `netstat` + owning-process, a curl against the claimed or a plausible health
path, the watchdog config file) before drafting the refined spec — the same discipline the
LIVE-INFRA-SYMPTOM CHECK shortcut already applies to bug reports, extended here to backlog specs
whose own Problem statement asserts an infra fact.

See also [[lango-board64-preauthored-adr-descriptions-exceed-charcap]] for the char-cap and
value/effort-idempotency findings from the sibling task in this same batch.

## Update 2026-09-16 (task 3137 TODO dispatch) — HTTPS front door now live too, but task 3135 itself is still untouched at `todo`

Task 3137 ("Migrate Jengo's own agent traffic into Observe mode...") names this task as a HARD
PREDECESSOR. Live-checking it again before blocking 3137 found more progress since the
2026-09-10 refinement: `https://<dev-host>/lango/health/ready` and
`https://<dev-host>/lango/` both now return 200 (health JSON: `database: ok`,
`revocationChannel: ok`) — the HTTPS/named-hostname front door this note's "remaining gaps" list
called out is now genuinely done, likely via the app's own path-based routing (PR #1, "Serve the
admin console from the control plane, at the root or behind a proxy path", already merged) rather
than a separate IIS reverse-proxy rule.

Still open, confirmed by grepping the repo: no "Phase 1"/"development-posture" banner exists
anywhere in the admin console source (`grep -ri "phase" src --include=*.tsx,*.ts,*.jsx,*.js` →
zero hits), so that Done-when item is still unmet. The reboot-survival test (`Restart-Computer`)
was not attempted — this is a shared multi-tenant dev server running many other sessions'
services, and a real reboot is exactly the kind of disruptive, hard-to-reverse action that needs
explicit human go-ahead, not something to unilaterally trigger from a TODO dispatch for a
DIFFERENT task (3137). The watchdog's `services.json` entry also still points at the old
`http://<ip-address>:5230/health/ready`, not the new HTTPS URL — a "How to review" item on 3135, not
a Done-when item, but worth fixing together with the banner.

Task 3135 itself remains at ClickUp status `todo` with zero implementation comments — only the
one refinement comment from 2026-09-10 exists. Nobody has picked it up as an implementation task
yet, so the remaining two gaps (banner, reboot test) are still real work for whoever takes it,
not just stale bookkeeping. 3137 was blocked on it rather than working around it, per the
UPSTREAM-DEPENDENCY SHORT-CIRCUIT — the reboot-survival gap specifically matters for 3137's own
premise (a 2+ week audit-log observation window is only trustworthy if Lango reliably survives a
crash/reboot without silent gaps).

## Update 2026-09-16 (task 3135 TODO dispatch, implemented) — banner shipped, watchdog url fixed,
found and fixed a real crash-detection regression the url fix would otherwise have caused

Implemented the two remaining gaps this note flagged: added the Phase 1/development-posture
banner to `admin-ui` (PR #11), and pointed `C:\ops\watchdog\services.json`'s `lango` entry at the
real HTTPS url. That second change is NOT as mechanical as it looks — see
[[watchdog-reverse-proxy-gateway-error-masks-crash-as-alive]] for the bug it would have silently
introduced (a crashed backend behind IIS/ARR answers 502, which the old `Test-Alive` logic
misread as "alive") and the fix to `watchdog.ps1` that closes it. Verified live twice: killed
`Lango.Api.exe`, ran the real watchdog script, watched it detect and recover the crash both times
against the new url.

Deliberately NOT done: the `Restart-Computer` reboot test. This is a shared multi-tenant dev
server running several other sessions' services (jengo-agi, sinema, jengo-live-meeting,
living-provenance-gallery, plus whatever else is concurrently orchestrating on this exact host) —
triggering a real reboot from a TODO dispatch for one task's Done-when checkbox is a
disproportionate, hard-to-reverse action affecting everyone else on the box, not something to do
unilaterally. Confirmed instead, live: the `Lango` scheduled task's boot trigger is enabled, and
the crash-restart cycle (the mechanism a reboot would also rely on) works end-to-end against the
new url. Routed to `review` with this explicitly named as the one remaining human-gated step,
rather than blocking the whole task on it or unilaterally rebooting to close the checkbox myself.

## Update 2026-09-25 (review round 2): a "verified live" claim went stale in 9 days, and three more traps

The review bounced PR #11 for a mechanical `AGENT_PROGRESS.md` add/add conflict (merge develop, keep
both entries). Doing that was 10 minutes; re-verifying the live claims the PR body made turned up the
real finding:

1. **The watchdog entry the PR "fixed" no longer existed.** `C:\ops\watchdog\services.json` was
   rewritten on 2026-09-22 (mtime) without the `lango` entry — and without `jengo-agi`,
   `living-provenance-gallery`, `jengo-commerce` either, all present in the 09-20 backup. Nothing
   watched Lango for 3 days and nothing alerted. Tell: `Get-ChildItem C:\ops\watchdog` shows the
   `services.json.bak-<date>-<reason>` chain; diff the newest backup against the live file. The
   09-22 rewrite made no backup of its own, i.e. it bypassed the convention — a read-modify-write
   from a stale copy, not a deliberate removal. Restored ONLY `lango` (in scope), left the other
   three alone (JengoAGI has its own boot-trigger `JengoAGI-Watchdog`, so its absence may be
   deliberate; I cannot tell for the other two). A separate entry, `JengoKnowledge`, uses a
   different schema (`healthUrl`/`type`, no `url`) that `watchdog.ps1` does not read, so it logs a
   false "DOWN ... ()" line every 5 minutes. Lesson: an ops file edited by many sessions needs
   the live state re-checked every time a prior comment claims it, not trusted from the comment.
2. **Natural reboots are reboot evidence.** This dev server cold-boots unplanned roughly daily
   (Event 41/6008; 22 boots between 09-10 and 09-25). `(Get-CimInstance Win32_OperatingSystem)
   .LastBootUpTime` vs `(Get-Process Lango.Api).StartTime` and `Get-ScheduledTaskInfo` LastRunTime
   showed the boot trigger firing at +24s and the process at +33s with no manual step — the exact
   mechanism a `Restart-Computer` test would prove, without rebooting a shared box. State it
   honestly as "unplanned boot, not a Restart-Computer I ran" and let the human accept it.
3. **SQLite dev instance = `EnsureCreatedAsync`, which never alters an existing DB.** `Program.cs`
   runs `MigrateAsync` only on Npgsql; on SQLite it calls `EnsureCreatedAsync`, so there is no
   `__EFMigrationsHistory` table and "EF migrations applied" is not a checkable item there. It also
   means the live `lango.db` (15 tables, built 09-16) will NOT gain the 4 tables develop added since
   (`webauthn_credentials`, `managed_ssh_authorized_keys`, `authorized_keys_reconciliation_runs`,
   `authorized_keys_drift_findings`); `/health/ready` would still say `database: ok`. Combined with
   PR #16's hard `Lango:Vault:ApiKey` requirement (see
   [[lango-vaultsecretresolver-3208-pr16-contract-verified-plus-deploy-gap]]) a naive redeploy of
   develop is unsafe. Live build deliberately left at the 09-16 one; filed task 4300.
4. **Process:** a `&&` chain that posts the comment after the status PUT aborts on the score/comment
   gate 422 and leaves NO comment behind. For this TaskManager, post the explanation comment FIRST,
   then PUT status+score (see [[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]]).
