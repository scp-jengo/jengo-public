---
title: Phantom option read — "feedback works" masks a permanently-failing probe
source: task 869cgcm6a (seo-god WordPress plugin "Test Connection" button)
type: pattern
date_integrated: 2026-04-19
tags: [wordpress, refactor-debt, qa-false-positive, ui-feedback, option-rename]
relevance_to_jengo: Explains why "add loading state + toast" fixes can land, pass automated UI-level checks, and still leave the user with an always-failing button. Tells the reviewer where to look next.
---

## TL;DR
A QA task named *"button shows no feedback"* had a PR that correctly added
loading state + inline ✓/✗ feedback. It shipped. Tests passed. A later
re-test reported *"testing failed: ✗ Base URL and API token are required"*.

From the user's seat that's **still** "no feedback" — the button renders
the same failure sentence every single click, no matter what they fill in
or save. The UI is dutifully echoing a server-side short-circuit.

Root cause was a **phantom option read**: the AJAX handler read
`get_option('seo_god_api_token')`, an option that **nothing in the
codebase ever writes**. The settings form input has
`name="seo_god_linked_token"` and the Activate flow calls
`update_option('seo_god_linked_token', …)`. So the read always returns
empty, `empty(...) || empty(...)` trips, the handler returns the
validation error, and the frontend faithfully displays it.

## The reviewer's trap
Three different verification modes all said "fixed":
1. **Code review** — JS has disabled-button + Connecting… + ✓/✗ states. Looks right.
2. **Jengo test agent** — grepped for the feedback wiring, confirmed it exists, marked PASS (2026-04-14).
3. **Automated integration test** — exercised `GET /api/wordpress/websites/{wid}/plugin-status`, returned 200, marked PASS (2026-04-17).

None of them exercised the actual user flow: "click the button on a
connected site, expect a green ✓". The user did that on 2026-04-17 and
reported the failure.

## Detection heuristic — `grep for writers`
When a read-side handler reports a value as missing, **grep for writers
of the option name it reads**:

```
grep -rn "update_option.*'<name>'\\|add_option.*'<name>'\\|register_setting.*'<name>'" .
```

If there are **zero writers** anywhere in the codebase, the read is
phantom — usually the remnant of a rename (option A → option B) where
the read sites were missed. The fix is a name substitution, not a
feature addition.

Extra signal: `register_setting('<group>', '<A>')` lines up but the
`<input name="<B>">` in the rendered form disagrees. WordPress
`options.php` persists by the input `name`, not by what `register_setting`
declared. Mismatch → "saved" value lands in option B, reads from option
A continue to see nothing.

## Broader principle — "feedback rendered" ≠ "feature works"
The acceptance criterion for a task framed as *"X shows no feedback"*
is not **"something appears after click"**. It is **"the happy path
produces a success state in some realistic environment"**. A PR that
makes the ✗ failure branch render nicely without ever producing a ✓
success should still fail review for a feedback task — the success
state is part of the feedback surface.

Same shape applies to:
- Error toasts that are always present because validation is too strict
- Loading spinners that never clear because the callback never fires
- Status rows that only flip to green when an unreachable endpoint responds

## Cross-connection
Adjacent to `silent-revert-of-merged-fix.md` (re-opened bug + prior
"already shipped" comment — verify the fix commit's diff is still in
HEAD). The symmetric failure mode here is subtler: the fix **is** in
HEAD, it just never produced the positive case. So the "silent revert"
check passes and the bug survives.

Adjacent to `mocked-service-hides-dbcontext-race.md`: in both, the test
apparatus examines something correlated with the feature (the wiring,
the status endpoint) instead of the feature's user-facing contract.

## Fix applied (task 869cgcm6a)
- `ajax_test_connection`: read `seo_god_linked_token`, accept optional POST
  `base_url`/`api_token` so the user can test pre-save, call the real
  authenticated endpoint `GET /api/account/profile`, 401/403/404-specific
  error hints.
- `admin.js`: send `input[name="seo_god_base_url"]` and
  `input[name="seo_god_linked_token"]` with the AJAX call.
- Left `class-seo-god-sync.php:313` + `class-seo-god-admin.php:834` (same
  phantom-option bug in the sync path) to a follow-up task to keep the
  diff scoped.
