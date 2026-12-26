# Lango 4638: rewriting an SSE reader from StreamReader to a byte loop drops the UTF-8 BOM strip (and how to mutation-check an unbounded-input test safely)

Task 4638 (<github-org>/lango PR #33, round 2 review, 2026-10-16). `HttpMcpUpstream.ReadEventStreamAsync` used
`StreamReader.ReadLineAsync`, which has no per-line cap, so a hostile app could send gigabytes without a newline.
The fix reads 8 KB byte chunks with a running wire-byte count and a small line splitter.

## What the rewrite silently changed

`new StreamReader(stream, Encoding.UTF8)` strips a leading UTF-8 BOM (`EF BB BF`) on its own. A hand-rolled byte
loop does not: the first line becomes `﻿data: ...`, no longer starts with `data:`, the first event is dropped
and the request ends as `ProtocolError`. Confirmed with a throwaway test on both sides (old reader passes, new
fails). The SSE spec says the stream is UTF-8 decoded, which includes dropping the BOM. Real MCP servers do not send
one, so it was left as a non-blocking note, but it is the kind of behaviour a `StreamReader` -> raw-bytes rewrite
loses without any test failing. Cheap fix: skip `EF BB BF` at the start of the first line.

**Check when reviewing such a rewrite:** list what the removed framework class did implicitly (BOM detection,
encoding fallback, CR/LF/CRLF handling, decoder state across reads) and look for a test per item.

## Mutation-checking a test whose input is unbounded

The new test feeds an endless newline-free stream (`Enumerable.Repeat(chunk, int.MaxValue)`). Running it against the
OLD reader would allocate until the 20 s timeout, on a shared orchestration host. Instead copy the test class into a
throwaway file with a finite repeat count (3000 x 4 KB = 12 MB), swap the old `McpUpstream.cs` in from `origin/develop`,
and assert on the read amount: old reader `BytesRead` = 12,288,000 (fails the `limit..limit+16 KB` range), new reader
passes. Then restore the file with `git checkout --` and delete the throwaway test. The tests for line splitting
(CRLF, bare CR, split UTF-8) pass on the old reader as well: they are regression guards for the rewrite, not proof of
the original bug, and only the byte-count and endless-stream tests discriminate.

## Shared-PR hold pattern (4635-4638)

PR #33 bundles four tasks reviewed separately. Each reviewer approves its own part, leaves its task in `review`, and
states that the reviewer who approves the last of the four merges and moves all four to testing. A later dispatch
that finds "APPROVED at head X" on one task must check the sibling tasks before merging.

Related: [[lango-sse-reader-4638-chunked-fake-stream-tests-bare-cr-limit-also-hits-handshake]] (the implementer's side of this task), [[lango-secret-redactor-stateless-interface-blocks-split-chunk-fix-4614]],
[[lango-auth-time-freshness-needs-relative-age-operator-not-fixed-literal-4635]].
