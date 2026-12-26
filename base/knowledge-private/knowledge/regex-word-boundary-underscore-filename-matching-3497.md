---
title: Regex \b word boundaries silently fail on filenames glued to digits/underscores
source: task 3497 (JengoDesktop, rule-based file classification engine), PR #37
type: discovery
date_integrated: 2026-09-17
tags: [regex, dotnet, file-classification, testing]
relevance_to_jengo: any future rule-based/keyword-matching classifier over filenames or path segments
---

# Regex `\b` word boundaries silently fail on filenames glued to digits/underscores

## Core Claims

1. .NET's `\b` (and most regex engines') word-boundary anchor treats `_` as a word character
   (`\w` includes `[A-Za-z0-9_]`), so there is NO boundary between a letter and an immediately
   following underscore or digit.
2. Real-world filenames routinely glue a keyword directly to a date/number/underscore with no
   separating space (`Factuur_2024.pdf`, `Invoice2024.pdf`, `report_v2.docx`) - exactly the
   shape `\bkeyword\b` is blind to.
3. This bug is easy to miss in review: the pattern `\bfactuur\b` LOOKS correct, compiles fine,
   and matches in an interactive regex tester against a hand-typed test string with a space
   after the keyword - it only breaks on the realistic underscore/digit-glued filename shape a
   unit test with a real example would catch.

## Key Concepts

- **`\w` includes `_`.** This is the root cause - most people mentally model "word boundary" as
  "boundary between letters and non-letters," but the actual definition is letters+digits+underscore
  vs. everything else.
- **Letter-based lookaround boundary:** `(?<![A-Za-z])keyword(?![A-Za-z])` - a negative
  lookbehind/lookahead requiring the adjacent character (if any) not be a letter. This correctly
  treats digits and underscores as valid boundaries, matching the intuitive "is this keyword
  glued to another word" question filename-matching actually needs answered.

## Architecture / Mechanism

Found while writing the required factuur/facturen plural-miss unit test for a JSON-config-driven
rule-based classifier (`RuleBasedFileClassifier` in `JengoDesktop.Host/FileClassification/`).
The initial ruleset used `\b(factuur|facturen|...)\b` and failed both of its own test cases:
`Factuur_2024_001.pdf` and `Facturen_Q1_2024.pdf` — both glue the keyword directly to an
underscore, so `\b` never fires at the closing boundary. Fixed by switching every keyword-style
rule in the default ruleset to the lookaround form.

## Implications for Jengo

Any future keyword/classifier ruleset matching against filenames, path segments, URL slugs, or
other machine-generated-adjacent-to-human-typed strings should default to the lookaround
boundary form, not `\b`, unless the input is known to always have real whitespace around
keywords (e.g. free-form prose). Write at least one unit test with the keyword glued directly to
a digit or underscore before trusting a `\b`-based pattern.

## Connections to Existing Knowledge

- [[jengo-desktop-file-organizer-architecture-facts-3500]] — the epic this classifier is a
  building block for.

## Actionable Takeaways

- When writing or reviewing a regex ruleset intended to match filenames/paths: search for `\b`
  and ask "would this survive `Keyword_2024.ext` and `Keyword2024.ext`?" If not, switch to
  `(?<![A-Za-z])...(?![A-Za-z])`.
- This is a good candidate for a stack-level C# coding rule (alongside the existing
  CancellationToken/async-void/captive-dependency list) if it recurs on a second unrelated task.
