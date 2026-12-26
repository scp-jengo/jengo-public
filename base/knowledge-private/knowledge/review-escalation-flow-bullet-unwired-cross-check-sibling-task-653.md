# Review check: multi-bullet task's 3rd deliverable unwired, only visible via a LATER sibling's stated dependency

**Confirmed:** 2026-08-23, JengoWork task 653 / PR #5 (<github-org>/jengo-desktop, "D4: Desktop
Policy Engine").

## Pattern

When a task description lists several deliverables as bullets (here: 1. deny-by-default
PolicyEngine, 2. audit log, 3. escalation flow), a PR can fully and correctly implement
bullets 1-2 with real tests/verification, while bullet 3 is entirely unwired — not
half-done, not buggy, just never touched — and the PR's own comment doesn't claim it either
(it only describes 1-2). This is easy to miss on a diff-only read because bullets 1-2 are
substantial and well-executed, and nothing about the diff *looks* incomplete from inside
itself.

The storage/UI side of bullet 3 can already exist, built by an EARLIER predecessor task in
the same stacked chain (here: task 652/PR #4 already built `ConsentStore.PendingServerRequests`
+ `RegisterServerRequests()` + `ResolveServerRequest()` + a working approve/deny UI reading
`pendingServerRequests`). That makes the gap even easier to miss: a reviewer who greps for
"is there an approval UI" finds one and stops, without checking whether anything actually
*calls* `RegisterServerRequests` to populate the list it renders. The list is always empty at
runtime — the UI is real but dead, because the wiring from bullet-1's new deny-decision path
into the pre-existing pending-request store was the one piece nobody built.

## Detection technique that worked here

Reading D4's task description alone left it ambiguous whether the escalation trigger was
D4's job or something deferred to a later phase. The tell came from reading the NEXT task in
the same numbered sequence (D7, task 656) *forward*: its own description states "Plan gaat
door de PolicyEngine (D4): alleen approved capabilities/scope, anders escalatie naar mens" —
i.e. D7 is explicitly designed assuming D4's escalation-to-human path already works. That is
a load-bearing dependency claim from a sibling task, not proof by itself, but it settles the
ambiguity: if D4 doesn't deliver the escalation trigger, nothing in the planned chain does
either, so it can't be an intentionally-deferred bullet.

General rule: when a task's own bullet list has a "how will this ever get exercised" gap and
the task belongs to a named, numbered plan/series, read forward through the SIBLING tasks'
own descriptions (not just backward through predecessors, as
`qa-charter-task-no-pr-verify-forward.md` already covers for a different scenario) — a later
task's stated assumption about what an earlier task already provides is real evidence for
scoping the earlier one.

## Confirming the gap was real, not just missing from the diff

1. Fetched the PolicyEngine.cs diff — confirmed `Evaluate()`/`Decide()` never reference
   `ConsentStore.RegisterServerRequests` anywhere (grep across the whole diff).
2. Fetched `ConsentGrant.cs`/`Program.cs`/`index.html` from the PREDECESSOR branch
   (`feat/enrollment-consent`, PR #4) via `gh api repos/.../contents/<path>?ref=<branch>` — found
   the storage (`RegisterServerRequests`), API surface, and rendering UI already exist and are
   correctly built, but grepped the whole D3 branch and found ZERO callers of
   `RegisterServerRequests` anywhere — confirming the trigger genuinely doesn't exist anywhere
   in the stack yet, not just outside this PR's own diff.
3. Verified deny-by-default actually holds for the default case (traced `ConsentGrant.FromProfile`
   defaults: `PersonalFiles`/`ScreenContext`/`BrowserContext` stay at `LOCAL_ONLY` unless a
   profile explicitly raises them, and `LOCAL_ONLY` ranks below `PolicyAction.RequiredLevel` for
   every action) — this confirmed bullets 1-2 are correctly implemented before flagging bullet 3,
   so the review didn't just pattern-match "3 bullets, 2 done" without checking 1-2 were actually
   right.

## Fix shape

One line: on a `Decide()` result with `Allowed=false` due to *insufficient level* (not an
invalid category/action — those aren't real escalation candidates), call
`_consent.RegisterServerRequests(new[] { req.Category })` inside `PolicyEngine.Evaluate()`.
Cheap, precisely located (`_consent` is already injected in the constructor), which is itself
useful review context: a CHANGES REQUESTED finding that comes with an exact one-line fix
location is far less likely to bounce than a vague "escalation flow missing" comment.

## Cross-references

- [[a client-platform-dual-system-settings-toggle-orphaned]] (an unconsumed toggle, same "the
  producer/consumer chain has a broken link that no single file's diff reveals" shape)
- `jengo-registry-machine/pr-dependencies.md` already tracks this exact stacked chain
  (D1->D2->D3->D4 in <github-org>/jengo-desktop) — worth checking that file's own entries
  forward/backward the same way for any task in a named series.
- `qa-charter-task-no-pr-verify-forward.md` (the sibling "search forward, not backward" pattern
  for verifying a different kind of task class)

## Update 2026-08-23 (round 2) — the fix wired the STORAGE half of the bullet, not the
NOTIFICATION half; a compound AC clause needs each clause checked independently

Round 1's fix (commit 37eda5a) correctly wired `PolicyEngine.Evaluate()` to call
`ConsentStore.RegisterServerRequests` on a genuine insufficient-consent-level denial, and
correctly excluded invalid-category/action and malformed-path denials from escalating
(`PolicyDecision.IsConsentDenial`, set only on the two real consent-gap branches in `Decide()`).
Rebuilt clean (0 errors, re-verified independently) and re-traced live against `ConsentStore` —
this half of bullet 3 is solid.

But the task's own bullet 3 text is a COMPOUND clause: "server vraagt aanvullende toegang ->
**lokale notificatie** + expliciete gebruikersgoedkeuring voordat de grant wijzigt". Round 1's
fix (and its own review) only verified the second half (explicit approval — `ResolveServerRequest`
correctly gates the grant-version bump behind an approve/deny click). The FIRST half — an
active local notification — was never built and was never checked for, in either round. The
storage-side fix makes a denied request appear in `PendingServerRequests`, but nothing tells
the user it's there:

1. `TrayApplicationContext.cs` (the Shell project, untouched by either PR round) already has
   the exact notification pattern needed — `PollTasksAsync()` polls `/api/tasks` every 5s and
   fires `_trayIcon.ShowBalloonTip(...)` on any task transitioning to `WaitingApproval`. There is
   no equivalent poll of `/api/enrollment`'s `pendingServerRequests` field and no balloon tip for
   a newly-appeared consent escalation.
2. `wwwroot/index.html`'s consent UI (`renderEnrollment()`, reads `enroll.pendingServerRequests`)
   is loaded exactly once at Systeem-tab open (`if (!envLoaded) loadEnv(false)`), with no
   `setInterval` refresh unlike the task list's own `refresh()` (2.5s). A user who isn't already
   on that tab at the moment the server escalates never learns about it without manually
   revisiting/rescanning.

Detection method: for each named entity in a compound AC bullet (here: two clauses joined by
"+"), verify each clause independently against the actual diff — don't let a correct fix for
clause 2 (with its own detailed AGENT_PROGRESS.md writeup and live-verification steps) create a
halo effect that makes clause 1 look covered too. Then, since the missing piece was a UI/UX
behavior (a notification, not a data-flow bug), check for an EXISTING sibling pattern in the
same codebase doing the analogous thing for a different data source (`PollTasksAsync`'s
WaitingApproval balloon) before assuming it doesn't exist anywhere — the codebase author
clearly knows this pattern and used it once already, so a reviewer should expect it to be
reused, not freshly invented, for the new escalation surface. Absence of reuse where an
established analogous pattern already exists in the same file is itself the tell.

General rule (adds to the existing pattern above): a task's escalation/notification AC bullet
is often really TWO checks — "does the event get RECORDED" and "does the event get ACTIVELY
SURFACED to the human" — and a fix (or a review) can satisfy the first while never touching the
second, since recording is a backend data-flow concern and surfacing is a separate frontend/
shell polling+notification concern that lives in a different file entirely (here:
`PolicyEngine.cs`/`ConsentStore.cs` vs `TrayApplicationContext.cs`/`index.html`). See also
`[[tsc-noemit-root-project-references-silent-noop]]`-style "a fix that looks complete because it
addresses the visible half of the bug" class, and the review protocol's own
PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC check (task 869eckrm1) for the general form of "an
existing sibling pattern the new code should have reused but didn't."
