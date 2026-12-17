---
title: A requirement stated only in the task's prose can survive a green happy-path review
type: lesson
tags: [engineering, review, process]
---

# A requirement stated only in the task's prose can survive a green happy-path review

A chat app PR shipped working streaming, a stop button, confirmation cards, a tool loop and mobile CSS, and its end-to-end test (log in, send, confirm) passed. A review still found a gap: messages rendered as plain pre-wrapped text, while the task's solution text said "markdown rendering including images". A happy-path test cannot reveal this unless the test message contains markdown and the assertion checks the resulting HTML tags.

Tasks mix testable done-when criteria with rendering requirements embedded in prose. After functional tests pass, re-read the solution text line by line, and for each concrete rendering or formatting noun (markdown, images, timestamps, badges, specific labels) grep the diff for evidence it is wired in.
