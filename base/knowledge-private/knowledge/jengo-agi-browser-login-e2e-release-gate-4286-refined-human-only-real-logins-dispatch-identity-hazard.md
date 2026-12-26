---
name: jengo-agi-browser-login-e2e-release-gate-4286-refined-human-only-real-logins-dispatch-identity-hazard
description: JengoWork 4286 (end-to-end test of Jengo AGI browser login for Claude Code and Codex) refined 2026-09-25 as a release gate split into a hermetic fake-CLI suite plus a bounded human runbook. Records the three non-obvious hazards (Disconnect on the dispatch identity stops every agent, tools/JengoAGI.Tests is a self-deploy gate, login-code screenshots leak secrets into evidence) and the negative-control idea for "ran under the chosen identity".
metadata:
  type: project
---

Task 4286 (board 1, backlog -> refined, value 13 / effort 13 / intent_confidence 66; seeded 8/5). It is the capstone of the
provider-login chain: HARD PREDECESSORS 4283 (extract shared login module), 4284 (Providers page + MCP tools, refined
earlier the same day) and 4285 (per-agent credential isolation). Related but not blocking: 4119 (cross-system trace) and
4176 (operational observability), both `todo`. The seeded comment "depends on #4283-#4285" was a roadmap-import stamp; the
body was a bare Goal / matrix / criteria list, so it needed the full Definition-of-Ready rewrite.

## Verified on <github-org>/jengo-agi origin/develop (2026-09-25)
- No provider-connection code exists (no ProviderConnection, no /api/providers, no providers page in wwwroot).
- `SelfDeployService.RunUnitTestsAsync` globs EVERY `*.Tests.csproj` and runs the whole project (no filter, 15 min timeout)
  before each self-deploy. So an E2E suite placed in `tools/JengoAGI.Tests` becomes a deploy gate: it must be hermetic and
  fast, tagged `Category=ProviderLoginE2E`. Playwright/browser passes stay OUTSIDE that project (run on demand).
- Harmless-command precedent: `ProbeRateLimitAsync` (no-tools "reply OK" prompt, start-then-poll because IIS/ARR 502s slow
  calls). For Codex there is no AGI code at all, so "harmless provider command" = the capability check 4283 defines.

## Decisions baked into the spec (so the next agent does not re-litigate)
1. **Split automated vs human.** Real provider pages need a human plus 2FA, so agents cannot finish a real login. Automated =
   fake provider CLI (login URL/code, then succeed / fail / expire / rate-limit) through the real API. Human = one-page
   runbook. Real runs are bounded to 4 fresh logins (2 providers x desktop + real Android phone) plus one cancel and one
   disconnect/reconnect per provider; everything else automated. Playwright device emulation is a supplement only: it does
   not prove a real phone's clipboard paste or app switch between the AGI page and the provider page.
2. **Dedicated test identity for real drills.** 4284's Disconnect deletes credentials and blocks new runs with that
   provider. Run it on the identity AGI dispatches with and every agent on that provider stops (including sessions like this
   one). Real-login and expiry drills use a dedicated test identity or an isolated instance.
3. **Restart drills on an isolated instance.** "AGI restart during login" cannot be done on production without the owner's OK
   (orchestration deploy rule). Restart = stop/start the in-process host on the same temp data folder.
4. **Negative control for identity.** "Ends with a harmless command under the selected identity" is only proven if the SAME
   command under an unconnected identity fails; otherwise the command may have run on the ambient login.
5. **"No usable orphaned credential" means the capability check fails**, not just "file gone" (Cloud Workspace's existing
   status is `fs.existsSync`, see [[jengo-agi-provider-connections-4284-refined-cloud-workspace-login]]);
   also assert no leftover login child process.
6. **Evidence itself can leak.** A screenshot of the login-code screen attached to the task or PR defeats "no secret in task
   descriptions". The runbook must mask codes/URLs before attaching. Planted-canary grep covers API/MCP output, page, logs,
   audit records, process args and environment; the manual runs grep the real logs for the code actually shown.
7. **Real "expired" is not reproducible by waiting**: revoke on the provider's account page (or damage the test identity's
   token file). Real provider rate-limit/outage cannot be induced: automated only, said explicitly.

## Inferred, unconfirmed (listed in the score comment)
"Linked to the cross-system trace and observability tasks" read as cross-references plus audit fields 4119/4176 can ingest,
not hard dependencies; "Android browser" read as a real phone; full matrix live was not assumed.

## Reusable pattern
For a human-in-the-loop "prove it end to end" gate: (a) list what only a human can do and bound it to the minimum real runs,
(b) put everything else in a hermetic suite with a sabotage check, (c) ask what a destructive test step does to the SYSTEM
DRIVING the test (here: Disconnect vs the dispatch identity), (d) treat evidence artifacts as a leak surface.
Sibling capstones: [[jengo-agi-closed-loop-proof-4280-refined-replay-protection-is-new-work-not-in-predecessors]],
[[jengo-agi-cross-channel-orchestration-e2e-harness-4047-refined-parent-4046-unbuilt]]; isolated-instance technique:
[[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]].

## Mechanics
- The dispatch prompt's task URL ends in a frontend slug (`.../task/Dukcw6aycM`); `GET /api/v2/task/<slug>` returns a
  non-JSON body. Use the numeric "Task ID" (4286). Same family as
  [[jengowork-comment-crossrefs-task-by-frontend-url-slug-resolve-via-list-dump-1628]].
- The Write tool cannot create files at the `C:\` root (`EPERM: mkdir 'C:\'`); use `C:\tmp\`. Bash can write `C:/x`, so the two
  tools disagree about what is writable.
- The skill file `clickup-refinement.md` is ~700 KB with very long lines: Read fails above 25k tokens, so use offset/limit
  windows of about 30-100 lines. The Phase 1-5 core is lines 1-320.
- Fitting the 2485-char cap (CRLF inflation counts every newline twice) took four trims: 2760 -> 2700 -> 2581 -> 2522 -> 2481.
  The builder's assert exited non-zero into a shell variable, so nothing reached the live task until it fit.
  Auto-advance to `refined` did not fire with description+value+effort+intent_confidence in one PUT; the explicit
  `{"status":"refined"}` PUT worked first time (no 422).
