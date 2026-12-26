# Dev-server  deploy convention: NSSM service + per-subdomain IIS reverse proxy + win-acme

**Date:** 2026-09-20
**Task:** 3772 (JengoWork board 70, Legal Platform / NotarisAI)

## What I found

This orchestration host IS the dev server (localhost from here - already
established in [[dev-server-ip-is-localhost]]). When a backlog ticket asks to
"deploy X to the dev server with a subdomain and SSL," the established, already-working
pattern (confirmed by reading a real deployed example, not inferred) is:

1. **App runs as a Windows Service via NSSM**, bound to a fixed `localhost:<port>`. Confirmed
   via `Get-Service` - e.g. "Sinema" is a real registered Windows service, not a scheduled task
   or a manually-launched process. `Get-ScheduledTask` for the same name pattern came back empty,
   so don't assume Scheduled Tasks are the mechanism just because they're easier to enumerate.
2. **One IIS site per subdomain**, physical path under `C:\inetpub\wwwroot\<name>`, with a
   `web.config` `<rewrite>` rule set that does exactly two things:
   - passes `.well-known/acme-challenge/*` straight through (`action type="None"`) so win-acme's
     HTTP-01 validation can complete
   - rewrites everything else to `http://localhost:<port>/{R:1}`
   Confirmed via `Get-Website` + reading `C:\inetpub\wwwroot\livingprovenance\web.config` verbatim.
3. **SSL is win-acme (Let's Encrypt)**, not Cloudflare-terminated - `Get-ChildItem Cert:\LocalMachine\My`
   shows a real per-subdomain certificate (e.g. `CN=<dev-host>`) issued this way,
   and the site's own IIS bindings include a `:443 (https)` entry once issued.
4. **Watchdog entry** (`C:\ops\watchdog\services.json`) uses `serviceName` for an NSSM-backed
   service (matches the "sinema" entry) vs. `taskName` for a jengo-agi-managed process - pick
   the field that matches how the process is actually supervised, not just whichever key looks
   more familiar.

Port allocation is just "read `netstat -ano` for currently LISTENING ports, find the first gap" -
`C:\ops\watchdog\services.json`'s own port list is NOT exhaustive (`jengo-commerce` on 5310 has
no discoverable NSSM/scheduled-task registration under an obvious name, so don't rely on service
enumeration alone either - cross-check both a live netstat AND the watchdog file).

## Why this matters

Task descriptions authored by (or translated from) a Linux-assumption mental model sometimes say
"Docker-container of systemd-service" - `systemd` doesn't exist on this Windows Server 2022 host at
all. Don't take that literal wording as a real technical choice to weigh; the actual established
convention on THIS host is NSSM, confirmed by precedent, not Docker (Docker Desktop IS installed
here and could work, but no existing deployed service on this host actually uses it for a small
app like this - NSSM+IIS is the pattern with real, working precedent).

## Reuse

Any future "deploy this app to the dev server" backlog ticket on this host: don't re-derive the
mechanism from scratch or default to Docker/systemd because the ticket says so - read one existing
comparable deployment's `web.config` + `Get-Service`/`Get-Website` output first, then write the
Technical notes section naming the exact same NSSM+IIS-rewrite+win-acme shape. This is faster and
more accurate than guessing from the ticket's own (sometimes Linux-flavored) phrasing.
