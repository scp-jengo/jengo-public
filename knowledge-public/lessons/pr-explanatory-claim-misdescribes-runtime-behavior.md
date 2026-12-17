---
title: A PR's own explanation can misdescribe runtime behavior while still meeting the literal ask
type: lesson
tags: [engineering, review, process]
---

# A PR's own explanation can misdescribe runtime behavior while still meeting the literal ask

A PR that shows the default-language translation as a placeholder for a missing one justified itself with "visitors currently see the default language's text". Tracing the lookup showed there is no default-language fallback in the cache layer: it queries strictly for the requested language and falls back to a literal string hardcoded at each call site, usually, but not necessarily, the same text.

The task's literal ask ("show the default translation as the placeholder") was met exactly. The false claim only made the PR's commentary imprecise, so the verdict was approve with a documentation-accuracy nit, not a blocker.

General check: do not treat a PR's explanation of why it is correct as ground truth; trace the cited runtime path. Then separate two questions: does the code meet the written acceptance criterion, and is the explanation accurate. A wrong explanation is a blocker only when the acceptance criterion depends on it.
