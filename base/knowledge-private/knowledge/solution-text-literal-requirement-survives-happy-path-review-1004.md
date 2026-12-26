---
name: solution-text-literal-requirement-survives-happy-path-review-1004
description: A task's Solution/DoD prose can name a UI requirement (e.g. "markdown rendering incl. images") that a functionally solid, fully-tested PR silently skips - only a literal diff of the Solution text against the shipped UI catches it, not the happy-path e2e test.
metadata:
  type: project
---

Task 1004 (coachingplatform, "Beheerder-chat 2/4"): PR #26 shipped a fully working chat app -
SSE streaming, stop button, confirmation cards, tool-loop, mobile CSS - and its own Playwright
e2e (login, send message, confirm proposal) passed. A review still caught a real gap: messages
rendered as plain `white-space: pre-wrap` text, but the task's Solution text explicitly said
"markdown rendering incl. images". Nothing in the happy-path test could have surfaced this -
plain text and unrendered markdown look identical unless the test message itself contains
markdown syntax and the assertion checks for the resulting HTML tags, not just visible text.

**Why:** Task descriptions on this board mix functional Done-when criteria (testable via
click-through) with UI/rendering requirements embedded in prose Solution text (not testable via
click-through unless you specifically probe for them). A thorough functional implementation
plus a green e2e run is not proof every line of the Solution section shipped - only a literal
re-read of that prose against the actual rendered output is.

**How to apply:** When reviewing (or self-verifying before marking `review`/`testing`) a UI task,
re-read the task's Solution/description text line by line after functional testing passes, and
for each concrete rendering/formatting noun it names (markdown, images, timestamps, badges,
specific button labels), grep the diff for evidence it's actually wired in - not just that the
surrounding feature works. Fixed here by adding `react-markdown` (images render via markdown's
default `![alt](url)` syntax) with a small `AiTekst` wrapper, verified live via a real LLM call
that a streaming reply actually rendered `<ul><li><strong>` tags, not just visible bullet text.
