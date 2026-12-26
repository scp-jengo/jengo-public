---
name: default-value-change-regresses-existing-records-missing-the-field-1731
description: Changing a record/schema default for an optional persisted field silently changes behavior for every EXISTING record that predates the field, not just genuinely-new ones - verify against real old data, not just the no-file/no-row case
metadata:
  type: project
---

Task 1731 (coachingplatform, JengoWork board 8): "default new tenants to English instead of
Dutch" looked like a two-line change (`InstellingenData.Taal = "nl"` -> `"en"`, plus the
`GET /api/branding` `talen ?? ["nl"]` -> `?? ["en"]` mapping). Both lines compiled, unit-tested
green, and satisfied the ticket's own literal Done-when checklist. A live re-check against this
repo's own committed dev fixtures caught a real regression neither the ticket nor the unit tests
surfaced: **two tenants' checked-in `instellingen.json` files have no `"taal"`/`"talen"` key
at all** (they predate those fields existing in the schema). `System.Text.Json` record
deserialization fills a missing key from the CURRENT compiled default at read time - so the
moment the record default flipped to `"en"`, every already-configured tenant whose file lacks
that key would silently start reporting `"en"` on every read, with nothing ever rewritten on
disk. This is invisible to a "does a fresh/no-file tenant get the new default" test, because
that test only exercises the `!File.Exists` branch - it never touches an existing file that is
missing the field.

A second, related bug surfaced from the same live check: the `talen` GET-mapping fallback was a
flat literal (`d.Talen ?? ["en"]`) independent of `d.Taal`. A tenant with an explicit Dutch
`taal` but no explicit `talen` array reported the self-contradictory `taal:"nl", talen:["en"]`.
Fixed by deriving the fallback from the tenant's own `taal` (`d.Talen ?? [d.Taal]`) instead of a
hardcoded value - correct regardless of which language is "the new default."

**Why:** unit tests written against `new InstellingenData()` (in-memory, no serialization round
trip) can't catch a JSON-deserialization-fills-missing-key regression - the record's own default
constructor and `JsonSerializer.Deserialize` fall back to the exact same source (the record's
declared default), so a test built purely from C# object construction is structurally blind to
"what does a pre-existing file on disk that never had this key actually do." Only reading a
real, previously-committed data file (or hand-constructing raw JSON missing the key, which is
what the fix's regression test now does) exercises the actual bug.

**How to apply:** whenever a task changes the default value of an optional/nullable field on a
record that gets JSON- or DB-persisted, don't stop at "does a brand-new/no-file/no-row case get
the new default" - also check whether any EXISTING persisted record could be missing that field
entirely (schema/field is newer than some already-written data), and if so, explicitly pin the
OLD default for the missing-key case at the read choke point (see the `LeesVanPad` fix in PR
#64) rather than letting deserialization silently reinterpret old data through new eyes. Grep the
project's own committed dev/test fixtures (not just production, which may be unreachable) for a
real example of the field being absent - `git log`-committed fixture data is often the cheapest
way to prove the regression is real rather than theoretical. See also
[[coachingplatform-1602-multilingual-split-1731-and-stale-local-path]] for this task's own split
history.

**Secondary, unrelated near-miss same session:** `rm -rf <worktree>/backend/Coach.Api/data`
(intending to delete a runtime-only data directory) on this case-insensitive Windows filesystem
also matched and deleted the real source folder `Coach.Api/Data/` (capital D, containing
`CoachDbContext.cs` etc.), breaking the build with `CS0246: CoachDbContext not found`. Recovered
immediately via `git status` + `git checkout -- backend/Coach.Api/Data/*.cs` (no `Data/` folder
was ever actually deleted from git's perspective, only the untracked runtime folder that turned
out to live at the worktree ROOT, `<worktree>/data/`, not under `Coach.Api/`). Lesson: on this
host, never `rm -rf` a path guessed by name alone - `ls`/`find` the actual directory first, and
treat any `rm -rf` inside a git worktree as needing a `git status` check immediately after, not
just before.
