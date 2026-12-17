---
name: generic-keyword-false-positives
version: 1.0.0
weight: 1.0  # DISCOVERED PRINCIPLE
status: CODIFIED
incident: illustrative
---

# Generic Keywords Cause False Positives in Classification

**Only use industry-specific keywords for entity classification - never generic web patterns**

## Problem

Generic web terms like "read more", "learn more", "subscribe" appear on virtually every website regardless of industry. Including them in classification keyword maps causes false positives:

**Example:**
- "read more" was included in Blog keywords
- Example Holiday Park (vacation rental site) has "read more" links
- Result: Example Holiday Park misclassified as Blog instead of Vacation_Rental

**Root Cause:** Generic web navigation terms are not discriminating signals - they appear on blogs, hotels, restaurants, shops, and every other type of site.

## Solution: Industry-Specific Keywords Only

**Principle:** Every keyword in a classification map must be specific enough that its presence strongly indicates the entity type.

```yaml
keyword_quality_test:
  question: "If I see this keyword, does it STRONGLY suggest a specific entity type?"

  strong_signals:  # INCLUDE
    - "book a room"     -> Hotel (booking action + room)
    - "vakantiepark"    -> Vacation_Rental (Dutch-specific)
    - "menukaart"       -> Restaurant (Dutch menu)
    - "openingstijden"  -> Attraction (opening hours)

  weak_signals:  # EXCLUDE
    - "read more"       -> Any website (generic navigation)
    - "learn more"      -> Any website (generic CTA)
    - "subscribe"       -> Any website (newsletter)
    - "contact us"      -> Any website (generic page)
    - "about"           -> Any website (generic page)
    - "home"            -> Any website (generic navigation)
```

## Implementation

### Keyword Validation Checklist

Before adding a keyword to any classification map:

```yaml
keyword_validation:
  check_1_specificity:
    question: "Does this keyword appear mostly on ONE type of site?"
    pass: "vakantiepark" (almost exclusively vacation rental sites)
    fail: "read more" (appears on every website)

  check_2_discrimination:
    question: "Can I distinguish entity types using this keyword?"
    pass: "per nacht" (discriminates hotels from restaurants)
    fail: "click here" (zero discriminating power)

  check_3_false_positive_rate:
    question: "What % of non-target sites also have this keyword?"
    threshold: "<20% false positive rate"
    pass: "reserveren tafel" (<5% on non-restaurant sites)
    fail: "more info" (>90% on all sites)
```

### Keyword Categories

```yaml
always_exclude:
  - read more, learn more, find out more
  - click here, view details, see all
  - subscribe, newsletter, sign up
  - contact us, about us, privacy policy
  - home, menu (navigation), search
  - share, like, follow, comment

always_include:
  - Domain-specific terminology
  - Booking/reservation actions with context
  - Industry jargon in target language
  - Price patterns with context (per nacht, per persoon)
  - Professional certifications/ratings (Michelin, sterren)
```

## Behavioral Tests

**Test 1: Keyword Specificity Check**
```yaml
scenario: Adding new keyword to classification map
expected_behavior: |
  Verify keyword passes 3-point validation:
  1. Specificity: appears mostly on ONE type of site
  2. Discrimination: distinguishes entity types
  3. False positive rate: <20% on non-target sites
  Do NOT add generic web terms
verification: |
  assert validate_keyword("vakantiepark") == True   # Specific
  assert validate_keyword("read more") == False       # Generic
  assert validate_keyword("menukaart") == True        # Specific
  assert validate_keyword("click here") == False      # Generic
failure_mode: Generic keyword causes misclassification
```

## Version History

**v1.0.0** - Initial public release
- Real example: "read more" caused Example Holiday Park misclassification as Blog
- Rule: Only industry-specific keywords, never generic web patterns
- 3-point validation: specificity, discrimination, false positive rate
- Status: CODIFIED
