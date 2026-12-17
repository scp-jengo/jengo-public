---
title: Regex `\b` silently fails on filenames where the keyword is glued to digits or underscores
type: lesson
tags: [engineering, review, process]
---

# Regex `\b` silently fails on filenames where the keyword is glued to digits or underscores

In .NET (and most engines) `\w` includes `_`, so there is no word boundary between a letter and a following underscore or digit. Real filenames glue keywords to dates and numbers constantly: `Invoice_2024.pdf`, `Invoice2024.pdf`, `report_v2.docx`. A pattern like `\binvoice\b` compiles, looks right, matches in a regex tester against a hand-typed string with spaces, and misses all of these.

Use a letter-based boundary instead: `(?<![A-Za-z])keyword(?![A-Za-z])`, which treats digits and underscores as valid separators.

When writing any rule-based classifier over filenames or path segments, test with realistic names (underscore and digit glued) and not only space-separated examples.
