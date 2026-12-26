# Lango 4638: SSE reader tests - a chunked fake stream behind a handler, bare CR, and a limit that also hits the handshake

Task 4638, PR #33 (<github-org>/lango, branch `fix/probe-bugs`), review round 1. Date: 2026-10-16. Scan finding 75f9e11652.

Round 0 shipped the byte-chunk reader (correct, confirmed by the reviewer's probe) but no tests, so review sent it back.

## Reusable recipe (tests/Lango.Proxy.Mcp.Tests/EventStreamReadingTests.cs)
- `ChunkedStream` hands back chosen byte[] chunks one read at a time and counts `BytesRead`: this makes "stream never reads more than limit + a chunk" assertable with `Enumerable.Repeat(chunk, int.MaxValue)` as the endless body.
- `StreamingHandler` is an `HttpMessageHandler` that answers POST #1 (initialize) with JSON, POST #2 (initialized notification) with 202, POST #3+ with `text/event-stream`, and non-POST (DELETE) with 202. Wire it via `AddHttpClient(HttpMcpUpstream.ClientName).ConfigurePrimaryHttpMessageHandler`. The request under test is then `session.RequestAsync(...)` with id 2.
- Slicing a UTF-8 payload at size 1/2/5 bytes splits multi-byte characters at every offset.

## Traps
- `McpGatewayOptions.MaximumUpstreamResponseBytes` is an `int`, and the same limit applies to the JSON handshake reply. A tiny limit in an SSE test fails in `OpenAsync` (ReadJsonBodyAsync), not in the stream under test: keep the limit above the handshake length (about 87 bytes) unless that is the point.
- Raw string literals `$$"""...{"a":{"b":..}}"""` break when the JSON ends in `}}`; build the JSON by concatenation.
- Bare CR: the round-0 reader dropped CR bytes, so "\r" line endings never terminated a line. Fixed with an `afterCr` flag: CR ends the line, an LF directly after is swallowed, and the flag survives across reads so a CRLF split between two reads is one ending.
- Not done: running the new tests against the old reader to prove they fail there.
