---
title: A client Windows host is a shared multi-tenant nginx box; SSH auth fails, WinRM works; default_server + Cloudflare-IP firewall is the durable Cloudflare-bypass fix
source: JengoWork task 3347
type: discovery
date_integrated: 2026-09-14
tags: [a client, infra, nginx, windows-firewall, winrm, cloudflare, remote-access]
relevance_to_jengo: a client Windows host fronts three separate live domains through one shared nginx instance — any future task touching this box needs the real topology and the working non-interactive access method, not the RDP-only assumption in SERVER_QUICK_REFERENCE.md.
---

# Shared nginx host: topology, access method, and the default_server/Cloudflare-bypass fix

## Core Claims

1. The host is NOT a single-purpose dev box. It runs ONE shared nginx instance (`C:
ginx`, WinSW-wrapped Windows service) fronting THREE independently live, Cloudflare-proxied production/dev domains (a workspace app with chat endpoints, a production SPA + Kestrel API, and an MCP endpoint).
2. SSH (port 22) is reachable but password auth against the stored admin credential FAILS (both `password` and `keyboard-interactive`). WinRM (port 5985, `Invoke-Command -Authentication Negotiate` with the same credential) works immediately once the target is in the orchestration host's `WSMan:\localhost\Client\TrustedHosts`. RDP was never tried: WinRM was sufficient and the session is headless.
3. Before this task, the box answered on bare IP / any unrecognized Host header with real content: HTTP 80 served a static dev dashboard (the box's de facto default because it was the first-defined `listen 80` server block with no explicit `default_server` marking), and HTTPS 443 served a real app and its real TLS cert for ANY SNI/Host: a Cloudflare-origin bypass.
4. Windows Firewall had separate any-source inbound Allow rules for ports 80, 443, 8080 ("Jengo Web Port 8080"), and 8090 ("Apache 8090 Dev") even though nothing was listening on 8090 at all (latent hole) and 8080 just duplicated a path already served under the 443 vhost.
5. Fix applied: (a) new explicit `server { listen 80 default_server; return 444; }` and `server { listen 443 ssl default_server; ssl_reject_handshake on; }` blocks in nginx.conf — `ssl_reject_handshake` (nginx ≥1.19.4) refuses the TLS handshake for unmatched SNI without ever presenting a certificate, cleaner than a return-444-after-handshake approach; (b) disabled (not deleted) the old any-source firewall rules for 80/443/8080/8090 and replaced 80/443 with new rules scoped to Cloudflare's published IP ranges (`https://www.cloudflare.com/ips-v4` and `/ips-v6`, fetched live, not hardcoded) — since ALL THREE domains on this box are Cloudflare-proxied (confirmed via `Server: cloudflare` + `CF-RAY` headers), this closes the bare-IP exposure AND the "correct Host header sent directly to origin" bypass in one durable network-layer change, without touching nginx vhost routing for the legitimate domains at all.

## Key Concepts

- **default_server drift**: nginx picks the FIRST `listen <port>;` block in the config file as the implicit default for that socket when none is explicitly marked `default_server` — a completely silent, easy-to-miss source of "wrong vhost leaks to unmatched requests" bugs, especially as a config file grows more `server{}` blocks over time by different sessions/people.
- **`ssl_reject_handshake on;`**: nginx directive (≥1.19.4) for a `default_server` TLS block that refuses the ClientHello outright based on SNI, before any certificate selection — the modern, more correct alternative to serving a dummy/self-signed cert or `return 444` after completing a handshake.
- **WinSW-wrapped nginx `-s reload` fails from WinRM Administrator**: `nginx.exe -s reload` opens a named Windows event (`Global\ngx_reload_<pid>`) to signal the running master process; this returned `Access is denied` from an Administrator-authenticated WinRM `Invoke-Command` session against this service (`StartName: LocalSystem`, wrapped by `C:\nginx\WinSW.exe`). Root cause not fully diagnosed (plausibly a session/token boundary WinSW or the named-event ACL introduces) — the practical fix is `Restart-Service -Name nginx -Force` instead of `-s reload`.
- **Restart-Service can hang in StopPending on this box**: the WinSW-wrapped nginx service got stuck in `StopPending` for 2+ minutes during this task (netstat showed 80/443/8080 already unbound, but the underlying `nginx.exe` master+worker PIDs stayed alive and "Responding: True") — plausibly blocked by long-lived proxied connections (the config has `proxy_read_timeout 86400`/`600s` in several blocks, e.g. the MCP and jengo-agi proxies). This caused a real ~2-minute live outage for two production domains (both share this one nginx instance) during the maintenance window. Recovery: `Stop-Process -Id <exact master PID> -Force` and `Stop-Process -Id <exact worker PID> -Force` (never a broad image-name kill) — WinSW/the Windows Service Manager then completes the stop and immediately starts a fresh instance with new PIDs.

## Architecture / Mechanism

nginx.conf lives ONLY on the server (`C:\nginx\conf\nginx.conf`) — no repo in `jengo-registry-machine` or elsewhere tracks it (same undocumented-server-config pattern already known for IIS `web.config` on the other two servers per `SERVER_QUICK_REFERENCE.md`). It already had 10 prior manual `.bak-*` backups from past ad-hoc edits (`nginx.conf.bak-20260810`, `...-a client`, `...-before443`, etc.) — this is a hand-maintained file, edit with a timestamped backup every time, same convention as before.

## Implications for Jengo

- Any future task on this host should try WinRM (`Invoke-Command -ComputerName <host> -Credential <admin credential from vault> -Authentication Negotiate`) FIRST, not SSH — SSH looks reachable (open port, correct banner) but silently fails auth, wasting a diagnostic cycle.
- Any future nginx.conf edit on this box should back up first (`Copy-Item` with a task-ID-stamped filename, matching the existing `.bak-*` convention already there) and should assume `nginx -s reload` will fail — go straight to `Restart-Service -Force`, and be ready to force-kill by exact PID if it hangs, since this box carries live production traffic that a hung restart directly affects.
- Any exposure/security task on this box needs to account for all three vhosts sharing one nginx instance and one firewall — a fix scoped to only one domain's traffic pattern (e.g. assuming only one domain uses 80/443) risks breaking a production app, which shares the exact same listen sockets.

## Connections to Existing Knowledge

- `jengo-registry-machine/SERVER_QUICK_REFERENCE.md` documents the host's IP/domain row but not the WinRM-works/SSH-fails finding, the multi-tenant topology, or the nginx setup — updated as part of this task.
- `backlog-security-ticket-unfamiliar-domain-is-own-infra-3347.md` (this task's refinement note) covers the ownership-check angle; this doc covers the actual remote-execution and fix mechanics.

## Actionable Takeaways

- Prefer WinRM over SSH for this host.
- Treat `nginx -s reload` as broken on this specific box; use `Restart-Service -Force` and be prepared to force-kill stuck PIDs.
- When editing this box's nginx.conf, remember it now has explicit `default_server` blocks for 80/443 at the top of the `http{}` block — any NEW vhost added later must use its own explicit `server_name`, never rely on being "the first block" for correct routing.
