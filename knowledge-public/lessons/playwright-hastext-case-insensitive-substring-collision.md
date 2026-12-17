---
title: Playwright hasText string matching is case-insensitive substring: silent collisions between 'X' and 'UnX' fixtures
type: pattern
---

# Playwright hasText string matching is case-insensitive substring: silent collisions between 'X' and 'UnX' fixtures

When `hasText` is a plain string (not a regex), Playwright matches any element whose text contains it as a case-insensitive substring. Fixtures that look distinct to a human, such as "Classified action" and "Unclassified action", collide: "unclassified" contains "classified". The failure shows as `strict mode violation: locator(...) resolved to 2 elements`, which reads like a real duplicate-rendering bug and costs debugging time.

Guidance:
- When seeding semantically opposite fixtures (classified/unclassified, valid/invalid, enabled/disabled), make sure neither name is a case-insensitive substring of the other. Prefixes like Un-, Non-, In- are the usual accident. Prefer genuinely disjoint words ("Routed action" / "Fallback action").
- Prefer the regex form with anchors (`hasText: /^Classified action/`) when fixture names are related.
- If a locator resolves to more elements than expected, check for a substring relationship between fixture strings before assuming an app bug.
