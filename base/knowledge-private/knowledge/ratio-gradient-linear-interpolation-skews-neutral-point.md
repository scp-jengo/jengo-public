# Linear min/max interpolation of a ratio metric misplaces its "neutral" point

**Confirmed:** 2026-08-09, task 46 (JengoWork board 3, taskmanager repo — Value/Effort/Priority
Score), commit a71df2e, reviewed and sent to `todo`. **Fixed** same day in commit edbd2c2 (the
log-scale interpolation below) — live Playwright re-check confirmed 5/1, 1/5, and 3/3 (including
the untouched-field default) all render the expected colors, and 3/3's badge color is now
identical to a task with Value/Effort never set. Task back at `review`.

## Pattern

When a feature computes a red→green (or any two-pole) gradient color for a metric that is
itself a **ratio of two independently-bounded inputs** (`Value/Effort`, `signal/noise`,
`completed/total`, any `numerator/denominator` where both range e.g. 1–5), interpolating
**linearly** between the ratio's structural min and max misplaces the "neutral" ratio (1.0,
i.e. numerator == denominator) far from the visual midpoint of the gradient — because the
space of possible ratios below 1 is denser than the space above it.

Concretely, for two inputs each ranging 1–5: the ratio's minimum is 1/5 = 0.2 and its maximum
is 5/1 = 5. A linear map `t = (ratio - 0.2) / (5 - 0.2)` puts ratio=1.0 at
`t = 0.8/4.8 ≈ 0.167` — one-sixth of the way from red to green, i.e. still visually red/orange
— not at `t = 0.5` (yellow), even though 1.0 is the mathematically "even" case a user would
expect to read as neutral.

This is dangerous specifically because **1.0 is usually the default** for any field that
defaults both inputs to their own midpoint (e.g. `Value = 3, Effort = 3` both default to 3 in
this codebase) — meaning every pre-existing record that has never had the new fields set will
render with a skewed-red badge instead of a neutral one, right at the moment a task's own
"sensible default" acceptance criterion is being graded.

## Fix

Interpolate on a **log scale** instead: `t = (ln(ratio) - ln(min)) / (ln(max) - ln(min))`.
When min and max are reciprocals of each other (as they are here: `min = 1/N`, `max = N/1`),
`ln(min) = -ln(N)` and `ln(max) = ln(N)` are exactly symmetric around zero, so `ratio = 1`
(`ln(1) = 0`) lands exactly at `t = 0.5` regardless of `N`. This is the correct general fix
whenever the two poles of a ratio gradient are true reciprocals of the same range.

## Detection recipe for review

Whenever a PR adds a gradient-color helper driven by a ratio of two bounded inputs:
1. Compute the ratio for each input's **midpoint** (the most common/default case).
2. Run it through the actual interpolation function (don't eyeball the formula — a
   `(x - min)/(max - min)` linear map "looks" correct and passes a cursory read).
3. Check whether the resulting `t` is close to 0.5. If the two poles are reciprocals of one
   range (1/N and N/1), any linear map will put the neutral ratio near `1/N` of the way up,
   not `0.5` — an easy, deterministic, no-browser-needed way to falsify the "smooth
   gradient"/"mid-gradient" claim a PR's own tests may assert without actually rendering it.

This class of bug ships clean through `dotnet build`/`npm run build` and even through a
`curl` round-trip verifying the *numeric* score (1.0, 5.0, 0.2 are all numerically correct) —
it only shows up when you evaluate the *color* function, which is exactly the kind of check a
non-browser verification pass skips. See also
[[review-selfheal-migration-parity-verify-against-entity-mapped-columns]] for the general
principle that a PR's own "verified live" claim about *numbers* doesn't cover a downstream
*color/visual* transform of those numbers.

## Reuse

Any future "priority score", "health score", "risk score" or similar ratio-driven badge in
any Jengo-adjacent codebase should default to log-scale interpolation when its two poles are
reciprocals, not linear — check this explicitly in review rather than trusting a PR's own
"continuous gradient, not discrete buckets" framing, which is true but insufficient.
