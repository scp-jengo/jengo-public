# Debate Thermometer 3800 (admin-only maker advice): already delivered by the batch PR; the real bug was an IAM claim-name mismatch

**Date:** 2026-09-20 | **Board:** JengoWork 73 | **Level:** 2 (verification pattern + auth gotcha)

## What happened
Task 3800 arrived as a plain `todo` with 0 comments. Following the lesson from 3801 (see [[debate-thermometer-remeasure-3801-duplicate-delivered-by-idless-batch-pr-mid-session]]), the FIRST action was `git fetch` of master over the SSH alias and a grep for the topic words (`advies|is_admin|ADMIN_EMAILS`). Result: batch PR #4 (no task IDs) already shipped `advies_maker` in the schema, server-side admin-only rendering, a snapshot rendered without advice, and the README section. No duplicate build happened this time; the session became an audit plus a narrow gap PR (#5).

## The non-obvious bug
`auth.py` read `info.get("roles")` from the IAM userinfo response. IAM (OpenIddict) emits the roles under the claim **`role`** (`Claims.Role`, `AuthorizationController.cs` userinfo, `claims[Claims.Role] = ...ToArray()`). So the "preferred" `debat:admin` role path could never fire; only the `ADMIN_EMAILS` fallback ever granted admin, and nothing errored. The task text even hinted at it ("haalt roles al *bijna* binnen"). Found only by reading the IdP source, not the consumer. Fix: `roles_from_userinfo()` reads `role` (array or bare string) and `roles`.

Also hardened: an email IAM reports as `email_verified: false` does not count for the allowlist (missing claim still counts, so a provider without the claim cannot lock the admin out), and the admin response gets `Cache-Control: private, no-store`.

## Verification pattern worth reusing (leak-prevention features)
- Test the *negative* on every surface: anonymous, non-admin (both locales), the public snapshot route (also as admin), the stored files on disk, and the new-measurement pipeline output. Use unique sentinel strings so any occurrence is a leak.
- **Mutation-check the tests**: revert the fix (7 tests fail), remove the template guard (8 fail). One mutation survived (snapshot rendered with `admin=True`) because the template has a second independent guard (`not snapshot and admin`); that is defence in depth, not a test gap.
- Test the auth wiring end to end through `/callback` with stubbed IAM responses; that is the test that proves the claim name, not a unit test of `is_admin`.

## Trap
`curl -b jar -H "Cookie: lang=nl"` REPLACES the jar's session cookie, so the admin request silently looked anonymous ("admin sees 0 hits") and nearly read as a real bug. Set the language via the app's own `/setlang/<l>` into the same jar instead, or pass one combined cookie string.

## Left for the owner
PR #5 not deployed. After merge: copy to `C:\deployed\debate-thermometer`, restart the service. To retire the email fallback: grant IAM role `debat:admin`, then empty `ADMIN_EMAILS`.
