# Frontend mirror of a backend gate can silently drop the backend's case-insensitivity

**Context:** taskmanager task 1452 / PR #62 (lane priority sort by Value/Effort score).
The backend gates "does this lane get score-sorted" off `Swimlane.LaneKind` via a
`HashSet<string>` built with `StringComparer.OrdinalIgnoreCase`
(`LaneKinds.PrioritySorted`). `BoardsController`'s swimlane-update endpoint validates a
`LaneKind` write case-insensitively against `LaneKinds.All` but then stores the caller's
literal casing verbatim (`lane.LaneKind = req.LaneKind`) — so a differently-cased value
("Intake" vs "intake") would pass validation and persist, and every *backend* consumer of
`LaneKind` still matches it correctly because they all use the same `OrdinalIgnoreCase`
set.

The PR's own technical notes explicitly call for a **frontend mirror** of this same gate
in `BoardView.tsx`, specifically so the board renders correctly even from a stale/cached
API response (the backend already returns correctly-sorted data; the frontend re-sorts
defensively in case the client is looking at cached items). The implementer wrote the
mirror as a plain JS `Set(['intake', 'refinement', 'ready'])` with `.has(lane.laneKind)` —
an ordinary case-*sensitive* string check. Nothing about "mirror this backend check on the
frontend for cache-resilience" carries over the backend's `OrdinalIgnoreCase` semantics;
JS's `Set.has` has no case-insensitive mode without an explicit `.toLowerCase()` normalize
step, and it's easy to reach for the direct literal-list translation without noticing the
backend's comparer is doing more work than "these strings, spelled exactly like this."

**Why this didn't block the PR:** every real code path that assigns `Swimlane.LaneKind`
today — the default-board seed in `BoardsController.EnsureDefaultBoard`-equivalent and the
one-time `Program.cs` self-heal backfill (`UPDATE Swimlanes SET LaneKind = CASE
LOWER(TRIM(Name)) WHEN 'backlog' THEN 'intake' ...`) — always writes the exact lowercase
constant literal. No product UI exposes a free-text `LaneKind` field at all (`LaneSettings.tsx`'s
`updateSwimlane` call never includes it), so the only way to introduce non-canonical
casing is a direct API call bypassing every shipped UI. Given that, this was flagged as a
non-blocking defensive nit in the merge comment rather than a CHANGES REQUESTED, per the
same proportionality as ORTHOGONAL-DEFERRED-DECISION / DOD-ASSERTS-PRE-EXISTING-PROTECTION
in the review protocol.

**Generalized check:** whenever a PR's own stated purpose is "mirror backend gate X on the
frontend for [caching/offline/resilience] reasons," and the backend's version of X uses a
case-insensitive comparer (`StringComparer.OrdinalIgnoreCase`, SQL `COLLATE NOCASE`, a
`.ToLowerInvariant()` normalize step before comparing), check whether the frontend mirror
preserves that same insensitivity — a literal translation to a plain `Set`/`===`/`indexOf`
check silently narrows the gate's real-world matching behavior. Verify severity by tracing
every write site of the gated field for whether non-canonical casing can actually reach
production (seed data, self-heal migrations, and product UI are the usual suspects) before
deciding whether this is a live bug or a defensive follow-up.

**Related:** this is a narrower, gate-specific cousin of the existing
`review-new-filter-copies-nonurl-pattern-misses-explicit-shareable-url-ac.md` /
`PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC` check family — "looks like a faithful mirror of
an established pattern" is exactly the blind spot that lets a semantic property (case
sensitivity, in this case; URL-persistence in that one) quietly not carry over.
