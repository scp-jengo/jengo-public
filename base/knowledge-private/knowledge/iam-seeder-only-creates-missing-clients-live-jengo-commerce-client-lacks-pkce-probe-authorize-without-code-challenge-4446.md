---
title: IAM seeder only creates missing clients - a live client row can drift from what the seeder declares (found by an unauthenticated authorize probe, task 4446)
source: JengoWork task 4446 (board 68, <github-org>/jengo-commerce PR #24), TODO dispatch 2026-10-09
type: discovery
date_integrated: 2026-10-09
tags: [iam, openiddict, pkce, seeder-drift, oauth-client, read-only-probe]
relevance_to_jengo: any claim "client X is registered with Y" for an IAM OpenIddict client; the seeder in git is not the live state.
---

# Lesson: the seeder in git is not the live state

`DatabaseSeeder.cs` in the IAM repo declares clients with `if (FindByClientIdAsync(...) == null) CreateAsync(...)`, so an already existing row is never touched. A client row can therefore drift from what the seeder declares. A read-only probe (below) showed one public client behaving differently from its siblings. Follow-up inspection of the stored requirements showed the row held a WRONG requirement string instead of OpenIddict's own constant (`ft:pkce`), and its JSON columns had formatting that OpenIddict's serializer never writes, so it had been hand-inserted rather than created by the seeder or the manager. An unrecognised requirement string is silently ignored: no error, the requirement is simply not enforced.

Takeaways:

1. "Seeder never updates existing rows" is true but may not be the cause; compare the live row with the seeder before blaming it.
2. The admin API for editing clients was a stub, so drift fixes go through a backed-up, compare-and-set data update, followed by re-probing.
3. OpenIddict 6 caches applications in memory and a raw data edit bypasses invalidation; re-probe over a quarter of an hour and do not restart the service without an explicit go.
4. Audit recipe for any client-drift ticket: list ALL clients' `Requirements`/`Permissions` side by side first; one odd row among many is the diagnosis.

# Reusable probe (no login, creates nothing)

`GET {IAM}/connect/authorize?response_type=code&client_id=<id>&redirect_uri=<uri>&scope=openid&state=x[&code_challenge=...&code_challenge_method=S256]`:
- 302 to the login page = client and redirect registered; 400 ID2043 "redirect_uri is not valid" = exact-match redirect check works (probe with a foreign host);
- a missing `code_challenge` must give 400 for a client with the PKCE requirement; always run a control against a client known to enforce it before concluding anything;
- `offline_access` and `openid` are protocol scopes that need no client permission, so a scope probe at this endpoint proves nothing about the token step.

# Also from this task

The ticket "add IAM login to the admin UI" was already shipped by earlier PRs; only the "documented" criterion was open. Before building, diff each acceptance criterion against develop and live; here the deliverable became an auth doc plus an honest finding.
