# Lango 4637: SSRF guard on the OIDC metadata fetcher - check and connect must use the same IP

Task 4637, PR #33 (<github-org>/lango, branch `fix/probe-bugs`, shared with 4635/4636/4638), review round 1. Date: 2026-10-16. Scan finding 34c17133d1.

## What round 0 got wrong (and the review caught by reading only)
- `ConnectCallback` resolved the host, checked the IPs, then `socket.ConnectAsync(context.DnsEndPoint)`, which resolves AGAIN: a hostile DNS can answer public for the check and <ip-address> / <ip-address> for the connect. The PR text claimed rebinding was handled.
- The allow-list was dead code: `IsAllowListed` never called, the callback passed `[]`, and no config existed. On-premises providers could never work.
- Blocklist gaps: <ip-address>/8, <ip-address>/10, `::`, NAT64 64:ff9b::/96, 6to4 2002::/16.

## What worked
- `OutboundNetworkGuard` (Lango.Federation): `IsBlocked(ip)`, `IsAllowed(host, ip, list)`, and `ConnectAsync(DnsEndPoint, allowList, logger, ct)`, which resolves once, filters, and connects to each permitted `IPAddress` (never the name). Allow-list entries are host names, IPs or CIDRs (reuses `Lango.Core.Cidr`); an allow-listed 10/8 does not open <ip-address>.
- Config: `Lango:Federation:AllowedPrivateNetworks` (string array, empty default) read in `ConfigurePrimaryHttpMessageHandler(sp => ...)`.
- Tests are real: a `TcpListener` on <ip-address> proves refused-by-default, refused via the name `localhost`, and allowed with `<ip-address>/8`. The fetcher tests use `StubHttp.Fail(url, HttpStatusCode.Found)` for the redirect case.
- Generic errors: `GenericFailure(what)` for transport errors, 3xx, non-2xx and non-JSON, so an HTML page and a refused connection read identically; detail via `ILogger` (optional ctor param, default NullLogger).
- `jwks_uri` comparison is scheme+host+port. The scheme-only difference can only be tested with a loopback http authority, because non-loopback http is refused earlier by `RequireTransportSecurity`.

## Traps
- Existing tests asserted the old "is not JSON / index page" text; they had to change, by design.
- Bash heredoc with odd apostrophes broke an inline python edit: write the script with the Write tool and run the file (see `bash-tool-heredoc-odd-single-quote-count-unexpected-eof.md`).
- Board 64 still needs todo -> busy -> comment -> review (see the 4636 note `lango-empty-contains-list-4636-...`).
- Left: Program.cs handler wiring is not run end to end against a live IdP (the API test factory replaces the fetcher).
