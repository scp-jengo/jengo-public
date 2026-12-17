---
title: The classic three-check redirect validator is one check short: control characters
type: lesson
tags: [engineering, review, process]
---

# The classic three-check redirect validator is one check short: control characters

A login flow accepted `next=<path>` only when it starts with `/`, does not start with `//`, and has no backslash. Its tests covered `https://evil`, `//evil`, `/\evil`. But `/<TAB>/evil.example` (query-encoded `next=/%09/evil.example`) passed. Browsers following the WHATWG URL parser strip ASCII tab, CR and LF from a URL before parsing, so it becomes `//evil.example`, a protocol-relative open redirect after a legitimate login. CR and LF instead crashed the redirect helper with a 500 (header injection guard).

Fix: also reject every control character (`ord(c) < 0x20` or `0x7f`). Test the validator directly with tab, CR, LF and VT, and end to end by checking that the evil host is absent from the `Location` header.

In review: probe any `startswith("/")` style allow check with control characters, probe the real redirect call and not only the validator, and remember a green suite proves little when the tests mirror the author's three checks. Also: merging the base branch can reveal semantic conflicts (a sibling test asserting the old status code) that git sees as no conflict at all.
