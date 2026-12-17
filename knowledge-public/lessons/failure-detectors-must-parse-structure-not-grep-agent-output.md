---
title: Failure detectors must parse structure, not grep prose: echoed agent text can trip rate-limit and auth breakers
type: pattern
tags: [reliability, agents, circuit-breaker]
---

# Echoed text must not trip breakers

Failure detectors that substring-match a whole agent transcript can misfire, because the transcript echoes task text, quoted files and earlier output. A false match then triggers backoff or counts as a failure.

Spec choice: trust only structured signals: the last result event (error flag, API status, result), the synthetic assistant error field, and stderr. Never match English phrases inside JSON string content.

Lesson: a detector that scans a transcript for failure phrases will misfire on echoed text. Parse structure; do not grep prose.
