---
title: Shared serializer options with `WriteIndented=true` silently break JSONL append files
type: lesson
tags: [engineering, review, process]
---

# Shared serializer options with `WriteIndented=true` silently break JSONL append files

A new append-only transcript file (one JSON object per line) reused the project's shared serializer options, as every other store write does. Those options set `WriteIndented=true`, which is harmless for one-document-per-file stores. For JSONL, the reader treats each physical line as a complete document, so an indented entry spanning several lines was split into fragments, and every test touching the transcript failed with "Expected depth to be zero at the end of the JSON payload".

For line-delimited formats use dedicated serializer options with `WriteIndented=false`, and put a test with a multi-property entry through a full write then read cycle. Reusing a shared defaults object is only safe for the file shape it was designed for.
