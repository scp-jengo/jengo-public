---
name: dutch-travel-keywords
version: 1.0.0
weight: 1.5  # ENHANCEMENT - domain-specific
status: pattern
incident: illustrative
---

# Dutch Travel Industry Keywords for NL Site Classification

**English-only keyword maps fail on Dutch travel sites - bilingual NL+EN keywords are critical for accurate entity classification**

## Problem

A travel context detection service using English-only keywords misclassifies Dutch travel sites:

**Example:** Example Holiday Park NL site classified as "Blog" instead of "Vacation_Rental" because:
- Dutch keywords like "vakantiepark", "bungalow", "huisje" not recognized
- English "read more" (generic web pattern) matched Blog category
- No Dutch domain hints (park, vakantie, bungalow in URL)

**Root Cause:** Keyword-based entity classification requires industry-specific terms in ALL target languages, not just English.

## Solution: Bilingual NL+EN Keyword Maps

**Add Dutch travel industry terms alongside English equivalents:**

```yaml
dutch_travel_keywords:
  accommodation:
    - kamer boeken       # book room
    - per nacht          # per night
    - overnachting       # overnight stay
    - verblijf           # accommodation/stay
    - vakantiepark       # vacation park
    - vakantieparken     # vacation parks (plural)
    - bungalow           # bungalow
    - huisje             # cottage/cabin

  restaurant:
    - menukaart          # menu
    - reserveren         # reserve
    - pannenkoe          # pancake (common NL restaurant type)
    - eetcafe            # eating cafe

  attraction:
    - activiteit         # activity
    - uitje              # day trip/outing
    - dagje uit          # day out
    - openingstijden     # opening hours
    - entree             # entrance/admission
    - attractie          # attraction
    - pretpark           # theme park
    - dierentuin         # zoo

  travel_agency:
    - pakketreis         # package trip
    - rondreizen         # round trips
    - reisbureau         # travel agency

  domain_hints:
    - park               # vacation parks
    - vakantie           # vacation
    - bungalow           # cottage rental
    - dierentuin         # zoo
    - dierenpark         # animal park
    - pretpark           # theme park
```

## Multi-Signal Scoring Architecture

**Don't rely on keywords alone - use multiple signals:**

```yaml
classification_signals:
  signal_1_schema_org:
    weight: 0.40
    sources:
      - Schema.org JSON-LD (@type: Hotel, Restaurant, etc.)
      - Microdata (itemtype attributes)
    strength: Highest (structured, explicit)

  signal_2_opengraph:
    weight: 0.25
    sources:
      - og:type meta tags
      - og:title, og:description content
    strength: High (standardized metadata)

  signal_3_keywords:
    weight: 0.20
    sources:
      - Page content keyword matching (NL + EN)
      - Domain/URL hints
    strength: Medium (heuristic, needs bilingual coverage)

  signal_4_html_structure:
    weight: 0.15
    sources:
      - Booking widgets presence
      - Price/availability patterns
      - Navigation structure
    strength: Lower (structural, indirect)

scoring:
  confidence_calculation: "sum(signal_weight * signal_match)"
  minimum_threshold: 0.50
  high_confidence: 0.80
```

## Illustrative Test Table (fictional sites)

| Site | Entity Type | Confidence | Primary Signal |
|------|------------|-----------|----------------|
| Example Pancake Farm | Restaurant | 1.00 | Schema.org + NL keywords |
| Example Hotel | Hotel | 0.92 | Schema.org + booking widget |
| Example Holiday Park | Vacation_Rental | 0.84 | NL keywords (vakantiepark) |
| Example Climbing Forest | Attraction | 0.51 | NL keywords (activiteit) |
| Example Theme Park | Attraction | 0.52 | NL keywords (attractie, pretpark) |

## Behavioral Tests

**Test 1: Dutch Site Classification**
```yaml
scenario: Classify Example Holiday Park NL website
expected_behavior: |
  Detect "vakantiepark", "bungalow", "huisje" keywords
  Classify as Vacation_Rental (NOT Blog)
  Confidence >= 0.50
verification: |
  result = classify("https://holiday-park.example.nl/...")
  assert result.entity_type == "Vacation_Rental"
  assert result.confidence >= 0.50
  assert "vakantiepark" in result.matched_keywords
failure_mode: English-only keywords classify as Blog (matched "read more")
```

**Test 2: Multi-Language Coverage**
```yaml
scenario: Site with mix of Dutch and English content
expected_behavior: |
  Both NL and EN keywords contribute to classification
  Higher confidence than single-language match
  No false positives from generic web terms
verification: |
  # Dutch hotel site with some English
  result = classify(dutch_hotel_with_english_content)
  assert result.entity_type == "Hotel"
  assert "overnachting" in result.matched_keywords or "per night" in result.matched_keywords
failure_mode: Only matches one language, misses the other
```

## Version History

**v1.0.0** - Initial version
- Dutch travel keywords: 25+ industry-specific terms across 4 categories
- Multi-signal scoring: Schema.org (40%) + OpenGraph (25%) + Keywords (20%) + HTML (15%)
- Test results: 5/5 correct classification of Dutch travel sites
- Key insight: Bilingual keywords critical for non-English market sites
- Status: pattern
