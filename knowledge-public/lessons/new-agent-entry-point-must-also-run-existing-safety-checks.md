---
title: A new entry point into an agent loop can thread its main scope but skip an unrelated safety classifier
type: lesson
tags: [engineering, review, process]
---

# A new entry point into an agent loop can thread its main scope but skip an unrelated safety classifier

A PR added an API-key entry point into an existing chat agent loop and correctly threaded the key's account and action scope through every tool call. It missed a second, unrelated mechanism: the chat entry point first keyword-scans the user's message for high-stakes content (legal threats and similar) and sets a `HighStakes` flag, which later forces approval even for accounts with a permissive auto-approve policy. The new entry point never called that detection, so any API-key client could get a high-stakes message auto-sent without review, where the same text via chat would be held. A throwaway test confirmed the flag stayed false.

It is easy to miss because the task text said "reuse the agent pipeline", and the safety check lives in the same class, called one step before the pipeline starts, so it reads as part of "the entry point" rather than part of "the pipeline".

Review rule: when a new entry point reaches an existing pipeline, diff the preparation steps of every existing entry point (classifiers, flags, overrides), not only the scope plumbing.
