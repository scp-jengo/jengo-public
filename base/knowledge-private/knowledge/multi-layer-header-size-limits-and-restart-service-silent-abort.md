---
title: Multi-layer HTTP header-size limits + Restart-Service silent-abort-on-stuck-dependent
source: task 869ebzc7m (jengo-agi, "Prevent HTTP 400 Request Too Long on maendeleo structurally"), 2026-07-31
type: discovery
date_integrated: 2026-07-31
tags: [http.sys, kestrel, iis, windows-services, cookies, oidc]
relevance_to_jengo: two reusable operational traps that will recur on any future IIS/Kestrel/Windows-service work on this box
---

# Multi-layer HTTP header-size limits + Restart-Service silent-abort-on-stuck-dependent

## Core Claims

1. An app reverse-proxied through IIS onto Kestrel has **at least two independent header-size ceilings** stacked in front of it: HTTP.sys's `MaxFieldLength`/`MaxRequestBytes` (registry, machine-wide) and Kestrel's own `MaxRequestHeadersTotalSize` (32KB default, per-app). Raising one just exposes the other as the new bottleneck — and they fail with **different status codes** (HTTP.sys: raw 400 "Request Too Long" page; Kestrel: 431 "Request Header Fields Too Large"), which is itself a useful diagnostic signal for which layer is currently binding.
2. PowerShell's `Restart-Service -Force` on a service with dependents can **silently abort the restart of the target service itself** if a dependent gets stuck stopping — the cmdlet throws a timeout error, but by then it may never have actually stopped/started the *target*. Registry-value-style config changes that only take effect on next load look "applied" (values are correct) while the running driver/process never actually reloaded them.
3. Set-Cookie's `Path` attribute is declared by the server and is independent of the URL the response came from. A cookie can be minted while handling a request to `/x` and still be scoped to `Path=/y` — the browser only cares about the declared attribute for future requests, not where it was issued. This makes path-scoping safe even when the mint-time request path doesn't match the cookie's intended scope.

## Key Concepts

- **HTTP.sys**: Windows' kernel-mode HTTP listener driver, shared by every IIS site on a box. `MaxFieldLength` bounds a single header line (e.g. one `Cookie:` header); `MaxRequestBytes` bounds the whole request line + headers combined. Registry-only, `HKLM\SYSTEM\CurrentControlSet\Services\HTTP\Parameters`, defaults both 16384 bytes, documented max 65534 / 16777216 (Microsoft KB820129).
- **Kestrel `MaxRequestHeadersTotalSize`**: ASP.NET Core's own limit, enforced entirely inside the .NET process, independent of whatever IIS/HTTP.sys already let through. Default 32KB.
- **`Restart-Service -Force` dependent-stop timeout**: when the target service has a running dependent, `Restart-Service` stops dependents first as part of the same operation. If a dependent (e.g. `W3SVC`) hangs in `StopPending`, the cmdlet's internal wait times out and throws — but this can happen *before* the target service (`HTTP`) itself was ever actually stopped, meaning the "restart" never happened despite the error looking like it was mid-restart. `Get-Service` on the target can still show `Running` throughout, masking the failure.
- **Cookie `Path` is a server-declared future-request filter, not a current-URL echo.** RFC 6265's default-path algorithm only applies when `Path` is *omitted*; an explicit `Path` value is honored regardless of the request path that set it.

## Architecture / Mechanism

Symptom chain observed live: raised HTTP.sys registry values → cycled `HTTP` service via `Restart-Service -Force` → it threw ("operation requested for service 'W3SVC' has not been completed") → `W3SVC` sat in `StopPending` → manually waited it out and `Start-Service W3SVC` → **retested the original bug and it was completely unchanged** (same 400 at the same 22.9KB threshold as before touching the registry at all). Root cause: `HTTP` itself was still `Running` the entire time — `Restart-Service` never got past stopping its dependent, so the driver never reloaded the new registry values. Fix: stop dependents and the target explicitly and in order (`Stop-Service W3SVC` → confirm `Stopped` → `Stop-Service HTTP` → confirm `Stopped` → `Start-Service HTTP` → `Start-Service W3SVC`), rather than trusting a single `Restart-Service -Force` call to handle the dependency chain atomically.

Once HTTP.sys was *actually* cycled, the 22.9KB case passed (previously reproduced 400) — but a 49KB case then failed with a *different* error: `431 Request Header Fields Too Large`, sourced from Kestrel's own 32KB default `MaxRequestHeadersTotalSize`, not IIS or HTTP.sys at all. This is a second, independent ceiling inside the .NET app itself, invisible until the first (HTTP.sys) ceiling was raised past it.

## Implications for Jengo

- When "raise a header/body size limit" tasks target an app sitting behind IIS→Kestrel, check for a Kestrel-side limit too (`MaxRequestHeadersTotalSize`, `MaxRequestBodySize`, `MaxRequestBufferSize`) — don't stop at the infra-layer (HTTP.sys/IIS) fix and assume the app layer inherits the new headroom.
- Never trust `Get-Service <target>` status alone as evidence a config-driving service restart actually happened, when the target has dependents. Verify with a **behavioral** before/after test (reproduce the actual symptom, not just "service shows Running"), not just a service-status check — this is what caught the silent-abort here.
- When restarting a Windows service with live dependents on this shared box (`HTTP`→`W3SVC`→`WAS`, or similar chains elsewhere), prefer explicit `Stop-Service`/`Start-Service` in dependency order over a single `Restart-Service -Force`, and confirm each step's `Status` before proceeding to the next.
- Cookie `Path` scoping can be applied at sign-in time (`OnSigningIn` / similar hook) even when the request that triggers sign-in lands on an unrelated path (e.g. an OIDC callback rewritten to the domain root by a reverse proxy) — don't assume the mint-time request path constrains what Path you can declare.

## Connections to Existing Knowledge

- Zero-tolerance Rule 24 (Process Termination Discipline — PID not image name) is the sibling caution for this same shared box: "a command scoped to what you think you're touching is often scoped to more." This entry is the service-restart-dependency-chain variant of that same lesson.
- `jengo-knowledge-private/knowledge/dotnet8-app-runtime-missing-rollforward-fix.md` and the Shared-Directory Installer Discipline rule (Rule 26) are the same family: this box runs live production services concurrently with any maintenance action, so "looks stopped/looks applied" needs independent verification, not just a status check.

## Actionable Takeaways

- For any future HTTP.sys registry change on this box: **stop dependents and target explicitly in order**, don't rely on `Restart-Service -Force` to handle the chain, and always re-reproduce the original symptom afterward rather than trusting the service's reported `Status`.
- For any future "raise a size limit" task on an IIS→Kestrel ASP.NET Core app: check both layers (HTTP.sys registry + Kestrel `KestrelServerOptions.Limits`) before declaring the fix complete — the error code (400 vs 431) tells you which layer is currently binding.
