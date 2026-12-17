---
title: Linear min/max interpolation of a ratio metric misplaces its neutral point
type: pattern
---

# Linear min/max interpolation of a ratio metric misplaces its neutral point

When a feature colours a red-to-green gradient from a ratio of two independently bounded inputs (value/effort, completed/total), interpolating linearly between the ratio's structural min and max puts the neutral ratio (1.0) far from the visual midpoint. For two inputs ranging 1-5 the ratio spans 0.2 to 5, and a linear map puts 1.0 at about one sixth of the way, so it still looks red or orange.

This is dangerous because 1.0 is usually the default (both inputs default to their midpoint): every record that never had the fields set renders with a skewed-red badge.

Fix: interpolate on a log scale, `t = (ln(r) - ln(min)) / (ln(max) - ln(min))`. When the poles are reciprocals (1/N and N/1) this is symmetric around zero and ratio 1 lands at exactly t = 0.5 for any N.

Review recipe: compute the ratio for the midpoint of each input, run it through the actual interpolation function and check that t is near 0.5. The bug ships through builds and numeric round-trip checks because the numbers are right; only the colour function is wrong, which is what non-browser verification skips. Use log scale for any ratio-driven score badge with reciprocal poles.
