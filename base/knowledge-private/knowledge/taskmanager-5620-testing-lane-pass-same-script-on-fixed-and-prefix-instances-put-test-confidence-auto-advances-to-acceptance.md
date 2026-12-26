# TaskManager 5620 - testing lane PASS: one black-box script on a fixed and a pre-fix instance; PUT test_confidence alone auto-advanced to acceptance

Date: 2026-10-16. Task: JengoWork 5620 (board 3), sprint start/end/plan gate actor (PR #413 merged 92859c1, restore PR #448, develop 9f451d6). Build and design: see [[taskmanager-5620-relaxing-a-human-only-guard-leaves-hardcoded-human-actors-sprint-gates-and-transition-events]].

## Result
PASS, test_confidence 86, task landed in acceptance. Build clean, Sprint tests 103/103, full suite 2682/2682 (4 m 14 s). Live HTTP on a real Kestrel copy of develop: agent Start/Plan(releaseNow)/End/PUT-activate refused by execution_release / allowed_transition, human controls unchanged. Live site was still on b60da52 (predates the fix), so nothing could be checked on the deployed site.

## What made the check convincing (reusable)
1. **Run the SAME script against two instances.** Second scratch worktree at the same sha with `git checkout <pre-fix-sha> -- <the production files>`, built and started on another port with its own SQLite file. The script scored 7/7 on the fixed build and 4/7 on the pre-fix one, and the three failures were exactly the bug in the ticket (agent start moved the unreleased task to todo, plan released it, end finished the sprint). A passing run that cannot fail proves little; this one demonstrably can. The 5 new unit tests did the same on their own (5 fail on the reverted files, 17 pass).
2. **Trap: `/api/version` is read from git HEAD**, so the reverted instance reports the fixed sha too. Label the instances by port/DB in your own output, never by version.
3. **Cover the path the reviewer said has no test.** PUT `/sprints/{id}` with `status:"active"` goes through the same StartAsync; agent left the unreleased task in planned, human moved it. Cheap to add to a live script, found nothing wrong.
4. **Seeding a Full-access agent over HTTP:** dev cookie user via `GET /api/auth/login` (human, not admin), seed `Users` + `ApiKeys` rows with sqlite3 (see [[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]]), then `POST /api/boards/{id}/access {userId}` as the human gives Full. Strip `DefinitionOfReadyItems` for the board or planned -> todo trips the DoR gate before the gate under test. End needs `Swimlanes.AllowedTransitionsJson` on the to-do lane set to `[busyLaneId]` (binds agents only).

## Score mechanics seen on JengoWork (board 3)
- `PUT {"test_confidence":86}` ALONE moved the task testing -> acceptance: the PUT's own response body already said `status: acceptance`, and a system comment "[CONFIDENCE] test_confidence 86 >= threshold 80: auto-advanced to 'acceptance'" appeared (all four scores >= 80). The separate status PUT in the testing-lane prompt is therefore redundant here; read `.status.status` off the score PUT's response and re-GET once, do not fire a second move blindly.
- Consequence for comment order: the auto-advance posts its own comment, so a test-evidence comment posted BEFORE the score PUT is not the newest one on the card afterwards. This run posted the evidence after the PUT (newest = evidence). Either way the task card preview of the newest comment should be the evidence, so keep that order: score PUT, then the evidence comment.

## Shell traps hit (Git Bash on the orchestration host)
- `"ConnectionStrings__Default=Data Source=x.db" nohup dotnet ...` fails ("No such file or directory"): a quoted assignment is parsed as the command. Use `nohup env ASPNETCORE_URLS=... "ConnectionStrings__Default=Data Source=x.db" dotnet bin/Debug/net10.0/TaskManager.Api.dll`. Run the built dll directly so there is ONE process, not `dotnet run` plus a child.
- Windows Python (`python -I`) cannot open `/c/temp/...` that Git Bash curl just wrote: pass `C:/temp/...`.
- A relative-dll start has no worktree path in its command line, so a `Win32_Process` filter on the worktree finds nothing. Find the PID by listen port (`Get-NetTCPConnection -LocalPort N -State Listen`) and stop only that PID.
- The base clone `C:\projects\taskmanager` sits on a stale `main`; always `git worktree add --detach <path> origin/develop`, and remove with `git worktree remove --force` afterwards (the reverted-files worktree has staged changes).
- `jengo-knowledge-private` local clone is 605 ahead / 1197 behind: commit knowledge from a fresh shallow clone, never reset the shared clone.

## Left open for a human
Confirm once on the live site after the next deploy that an agent sprint start leaves an unreleased task in planned; make sure this lands in the main release together with 5612.
