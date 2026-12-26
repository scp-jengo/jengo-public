---
title: Jengo Calendar 5648 (CAL-10, Milestone 2 multi-tenant + sharing) - triaged V55/E34/U5/IC80; IAM members endpoint is manager-only so Calendar needs its own membership mirror
source: JengoWork task 5648 (board 93, Jengo Calendar), session agent-3d9738, run 1072, 2026-10-23
type: discovery
date_integrated: 2026-10-23
tags: [jengo-calendar, jengowork, prioritization-lane, multi-tenant, iam, calendar-sharing, triage]
relevance_to_jengo: whoever refines or builds CAL-10 starts from this repo/IAM map instead of re-reading both codebases
---

# 5648 - CAL-10 Milestone 2: multi-tenant + IAM organisations + calendar sharing

## Handling
Catch-up-sweep dispatch (`prioritization backlog -> prioritization backlog`, run 1072). Card already carried V55/E34/U5/IC75 and 0 comments. Judged independently, kept the three scores, raised IC to 80. Order used (same as 5663): outcome call first with the prompt's `sh-` id and NO `transition` (run -> completed, "outcome recorded; no transition was requested", rationale stored as one comment 33019), then `PUT status=prioritized` (200, no `err`, chained straight to `someday` - same landing as 5710 and 5730), then `PUT intent_confidence=80` alone (stayed `someday`). The prompt carried a working `sh-` id this time; the activity log had no `dispatched` event, so the prompt is where to look first when it states a CorrelationId.

## Repo facts (origin/develop of `owner/jengo-calendar`, clone `<jengo-root>-calendar`)
- Single-user all the way down: `AppUser` (IamSubject) -> `Employer.UserId`, `Shift.UserId`, balances, declarations, options, unplanned, preferences. `UserId` is referenced in all 8 endpoint files, `Program.cs`, `GoogleCalendarService`, `CalendarMcpToolProvider` (650 lines).
- No tenant / membership / calendar / permission entity. "Calendar" = one `CalendarLink` row (Google calendar id + encrypted refresh token + SelectedCalendars JSON) per user.
- OIDC client requests only `openid profile email` (`Program.cs` ~line 84). `register-iam-client.py` registers the client permissions.
- `docs/ARCHITECTURE.md` already states the target: IAM is authoritative for identity/organisations/permissions, per-calendar levels private / free-busy / read / schedule / manage / admin, milestone 2 validation = "team shares availability securely".

## IAM facts (origin/develop of `iam-system`)
- `Tenant` entity has `Type` (Building/Floor/Room/Organization), parent tenant, per-tenant roles via `UserRole.TenantId`.
- `/connect/userinfo` emits a `tenants` claim (`[{id, name, role}]`) when the `tenants` scope is granted; `tenant_id` single claim is used by IAM's own resolvers.
- **Trap:** `GET /api/tenants/{id}/members` is `[Authorize(Roles = "SuperAdmin,BuildingOwner,BuildingManager")]` plus a manager check. A plain team member's token cannot list teammates, so free/busy between colleagues cannot come from a live IAM members call made with the member's own session. Options: Calendar keeps its own membership mirror filled from the `tenants` claim at login (needs the `tenants` scope added to the client), or a service credential with a tenant-manager role.

## Open design questions for refinement
1. Do permissions attach to Google calendars (`SelectedCalendars`) or to a new internal Calendar object? (Recommendation: internal Calendar + ACL, Google link stays the sync detail.)
2. Is the personal workspace an IAM tenant or implicit (no tenant)? The "employer never sees an employee's personal calendar" rule is easiest if personal = no tenant and ACL default = private.
3. Membership mirror vs service credential (above).
4. Suggested split: (a) Calendar + ACL + additive migration, (b) tenant membership from IAM, (c) free/busy + find-common-slots + sharing UI (en/nl strings; `check_i18n.py` / `verify_i18n.py` gates apply).

## Links
- jengo-calendar-5730-ai-chat-and-mcp-oauth-triage-v34-e21-u5-oauth-port-lacks-apikey-rows.md
- jengo-calendar-5710-recurring-shift-defects-root-causes-in-code-triage-v55-e21-u21.md
- sibling not yet triaged by this pass: 5649 (CAL-11, Milestone 3), same V55/E34/U5/IC75 pre-fill, `prioritization backlog`
