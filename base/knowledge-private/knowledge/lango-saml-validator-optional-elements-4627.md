# Lango: an assertion validator must not treat missing optional elements as success (task 4627)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement of a scan finding

- Pattern: every temporal/audience/confirmation check sits inside `if (element is not null)`, an instant parser returns null for unparsable input and callers read null as "no limit", and an empty recipient is skipped. A missing or malformed element therefore passes validation.
- A replay-cache entry that expires earlier than the acceptance window (acceptance runs to expiry plus clock skew) lets a replay in the skew tail through.
- Spec: require all three parts, fail closed on unparsable instants, keep the replay record until latest expiry plus skew, no lenient opt-out. Existing test fixtures always included all elements, so negative tests need new variants.
- Generalisation (same family as the fail-open selectors in `lango-glob-single-star-backtracking-never-retries-double-star-4628.md`): "optional element => skip check" and "parse failure => null => unlimited" are the two classic fail-open shapes; a security validator should treat both as rejection.
