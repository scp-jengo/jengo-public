# Lango: a hand-rolled glob matcher must retry an earlier `**` (task 4628)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement of a scan finding

- A two-pointer glob scan that remembers only ONE star position cannot back up to an earlier `**` when a later single `*` is blocked by a separator, so it returns false where a match exists (false negatives such as `**/*.env` against `a/b.env/c.env`).
- A false "no match" on a Deny selector means the Deny never applies, so glob correctness is a security property wherever globs select policy targets.
- Fix shape: also track the last `**` separately; when the single-star branch would fail at a separator, retry from that `**` one character further. Do NOT make `*` cross separators. Keep it allocation-free (hot path).
- Test shape: seeded random patterns/values compared with a simple reference matcher (recursive or regex), plus the existing hand-picked cases.
- Generalisation: any hand-rolled "remember the last wildcard" matcher is only correct with a single wildcard class; with two classes (segment-scoped vs crossing) it needs a fallback per class. Differential testing beats hand-picked cases.
