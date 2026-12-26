---
name: backlog-task-fully-scored-but-never-transitioned-3148
description: A JengoWork backlog task can have a complete, template-shaped description PLUS value/effort/intent_confidence already non-null, and still sit at status=backlog with zero comments — a prior refinement session's content work finished but its status PUT never happened (or never took).
metadata:
  type: project
---

Task 3148 (Lango, board 64) was dispatched as a normal ClickUpTask_BACKLOG job. The Phase 1
GET showed `status=backlog`, zero comments — the LIVE-STATUS GUARD's normal read of "no
comments + low orderindex = fresh work" would suggest starting refinement from scratch. But
the description was ALREADY in the exact Problem/Solution/Done-when/How-to-test/How-to-review/
Technical-notes template shape, and `value` (13), `effort` (3), and `intent_confidence` (85)
were all already non-null.

This is a distinct failure mode from the documented "status collapsed to backlog" blind spot
([[backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog]]) — that one is
about a task regressing FROM further along back to backlog. This one never advanced past
backlog in the first place, despite the refinement content and all three score fields being
complete. Most likely explanation: a prior session PUT the description and the score fields
in one or more calls that didn't include `status`, and either never reached the final status
PUT (session cut off) or the auto-advance condition documented in
[[jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392]] didn't fire
because the fields weren't all sent together in one call.

The description also carried the mojibake artifact from
[[jengowork-task-put-description-utf8-mojibake-task397]] (an em-dash written by that prior
session decayed to U+00B7 '·', not the more commonly-seen '??"' pattern — the exact garbage
byte sequence varies, don't grep only for the previously-documented shape).

**Lesson:** before assuming a zero-comment backlog task needs refinement FROM SCRATCH, check
whether the description already matches the template AND whether value/effort/intent_confidence
are already non-null. If so, the real task is verification (does the existing spec still hold up
against the current code?) plus a mojibake sweep plus the status PUT — not a fresh Phase 2/3
drafting pass. Re-writing a good spec from scratch when it already exists risks losing accurate,
already-researched content for no reason, and duplicates the analysis work for free.

**Mojibake sweep tip:** don't assert only `"�" not in desc` (U+FFFD) — the actual replacement
character can be a different single byte reinterpreted as Latin-1 (here `·`, MIDDLE DOT).
When suspecting mojibake, print each character's `ord()` around the suspicious span rather than
checking for one specific known-bad codepoint.

**Update (task 3138, same session cluster):** the very next Lango backlog task refined showed
the identical shape (template-complete description, value/effort/intent_confidence already
non-null, zero comments) but with NO mojibake and a description that read as freshly written
straight from its ADR, not edited by a prior agent session. That makes the "prior refinement
session ran out of turns before the status PUT" explanation above look less likely than a
simpler one: the whole board was probably bulk-seeded directly from `docs/adr/*.md`, with
value/effort/intent_confidence computed at seed time, and never touched by a real Jengo session
before now. Task 3138's description was also 4119 characters — 65% over the 2485 hard cap —
which a seeding script wouldn't know or care about but a refinement pass must still fix. See
[[lango-board64-preauthored-adr-descriptions-exceed-charcap]] for the char-cap and
predecessor-check findings specific to this board.

**Correction (task 3141, same session cluster) — the "·" is NOT mojibake, it's house style:**
the mojibake theory above (em-dash decayed to U+00B7) does not hold up. `grep -c "·" docs/adr/*.md`
in the Lango repo hits every single ADR file, always in the exact same role — as a title
separator (`# 0001 · Default deny and the combining algorithm`) and as an in-prose dash
substitute (`already exists · the vault already hands out credentials`) — confirmed in the
git-committed source files themselves, never touched by any Jengo API call. This is the Lango
project's actual house typography (an interpunct used the way most prose uses an em dash), baked
in at authoring time, and the board-64 seed script copied it through faithfully along with the
rest of the ADR prose. Do not "fix" `·` in a Lango board-64 description as if it were corruption
— stripping or replacing it would be the agent introducing a real regression into an accurate
spec. The general mojibake-sweep technique from `jengowork-task-put-description-utf8-mojibake-task397`
(check `ord()` around a suspicious character rather than assuming one known-bad codepoint) still
applies to any decay genuinely introduced by a Jengo PUT — it just wasn't what happened here.
Also confirmed on 3141: verifying a pre-seeded spec's technical claims against the actual
codebase (grep the named classes, read the cited ADR directly) is worth doing even when the spec
looks complete — on 3141 it paid off immediately: `CompositeAuditSink.AppendAsync` in
`InMemoryAuditSink.cs` matched the described bug exactly, and ADR 0016 already named the same gap
in its own "Consequences" section, which is strong grounds to trust the rest of the spec too.
3141's description was 2327 characters — under the 2485 cap, no rewrite needed.

**Third occurrence (task 3136, same session cluster) — a plain dependency-bump ticket, not ADR-sourced, plus a false-mojibake tooling trap:**
task 3136 ("Bump SQLitePCLRaw.lib.e_sqlite3 past the NU1903 advisory") showed the identical
shape again (complete Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes
description, value=5/effort=1/intent_confidence=90 already non-null, zero comments, status
stuck at `backlog`) — confirming this isn't limited to ADR-derived tickets; a plain security/
dependency task got the same bulk-seed treatment. Live verification paid off again: `dotnet list
package --vulnerable --include-transitive` against the actual Lango solution confirmed the exact
package/version/advisory the description named (`SQLitePCLRaw.lib.e_sqlite3` 2.1.11, High,
GHSA-2m69-gcr7-jv3q, via `Microsoft.EntityFrameworkCore.Sqlite` 10.0.10 in `Lango.Api` and
`Lango.Api.Tests` only), and `Program.cs` confirmed prod uses `UseNpgsql` with `UseSqlite` only
as a connection-string-absent fallback — exactly matching the Technical notes' "not the deployed
control plane" claim.

**Mojibake-sweep tooling trap:** checking task 3136's description for the same `·` house-style
character via `curl ... | python -c "... json.load(sys.stdin) ..."` produced what looked like
FRESH real mojibake — each `·` appeared as TWO separate high-codepoint characters (`0xC2`, `0xB7`)
instead of one `0xB7`, the exact shape the original (wrong) mojibake theory in this file
predicted. This was a tooling artifact, not server-side corruption: git-bash's `python` reads
inherited stdin without forcing UTF-8 on this host, so piping `curl`'s UTF-8 bytes through a
shell pipe into `sys.stdin`/`json.load(sys.stdin)` re-decodes them incorrectly. Fetching the same
task via `urllib.request` directly inside the Python process (no shell pipe in the middle)
decoded the identical bytes correctly as one `0xB7` character each — confirming, again, real
house style, not corruption. Lesson: when sweeping a JengoWork description for mojibake, fetch
with `urllib.request` (or explicitly set `PYTHONIOENCODING=utf-8` before piping) rather than
piping `curl` output through a shell pipe into Python's stdin — the pipe itself can manufacture
a false-positive mojibake signal indistinguishable from the real thing without this fix.
