---
id: refinement-verify-ticket-counts
tags: [clickup, refinement]
domain: refinement
---
# Refinement hygiene: verify ticket-claimed counts with grep

**Context:** ClickUp backlog task 869cyq5yr stated "16 placeholder-testen gebruiken allemaal dezelfde generieke cover afbeelding" and listed 16 test names. Both the ticket body and the initial Explore sub-agent report accepted the claim at face value.

**Reality:** grep for the exact URL `1516321497487-e288fb19713f` across `backend/Data/Seed*Test.sql` returned **14** matches, not 16. Two tests (`SeedHoganhpiTest.sql`, `SeedWpiTest.sql`) already carried distinct Unsplash URLs. The Explore agent had even reported line numbers for those two files — fabricated from pattern-completing the list, not verified.

**Pattern:** Ticket claims of the form "N files do X" or "all M items share Y" are frequently off-by-a-few. The ticket writer counted from memory or an earlier snapshot; the codebase has drifted. Repeating the count into the refinement spec without verifying locks the downstream developer into an inaccurate scope.

**Rule for refinement sessions:**

1. When a backlog task states a count ("16 tests", "all 12 components"), always verify with a direct grep against the named artifact before committing the count to the refinement description.
2. When the Explore sub-agent reports file-level findings, spot-check at least 2 entries with grep — agents will pattern-complete plausible-looking line numbers when the underlying file doesn't actually contain the match.
3. If the verified count differs from the ticket, surface it explicitly in the refined description as an "Audit:" line. Do not silently correct — the discrepancy itself is useful context for the implementer and for the ticket writer.

**Example audit-line used in 869cyq5yr refined spec:**

> Audit: 14 of 16 tests share the URL; `SeedHoganhpiTest.sql:40` and `SeedWpiTest.sql:58` already distinct — replace only if still generic.

**Related:** `clickup-refinement.md` skill, Phase 2 ("Analyze the codebase"). Consider adding a verification step between Explore report and description writing.
