---
title: jengo-desktop WebView2 shared-profile pattern — human session polling, never an agent API key
task: 915
repo: <github-org>/jengo-desktop
pr: 19
date: 2026-08-28
---

## Pattern

When a jengo-desktop feature must act with a HUMAN's own authenticated session against a
server endpoint that deliberately rejects any API-key/agent principal (a real "human in the
loop" gate, not just role-based auth), don't try to reproduce that session in a plain
`HttpClient` — there's no credential an agent could legitimately hold that would satisfy it,
and trying defeats the whole point of the gate.

Instead: create a `WebView2` Form pointed at the real page on that server, using the SAME
`userDataFolder` (`%LOCALAPPDATA%\JengoDesktop\WebView2`) as any other WebView2 already in the
app (e.g. `LauncherForm`, which points at the local Host UI). WebView2 profiles isolate cookies
per-origin already, so sharing the folder across windows pointed at completely different
origins is safe — it just means a login performed in ANY window sharing that profile is
visible to every other window sharing it too.

Poll by running `CoreWebView2.ExecuteScriptAsync("fetch('/api/...').then(...)...")` — a
same-origin `fetch()` executed *inside the already-navigated page*, not a separate HTTP
client. This automatically carries whatever session cookie is present for that origin in the
shared profile, with zero credential-plumbing code. If the human hasn't logged in yet, the
fetch's `.then()` chain naturally fails (redirect-to-login HTML instead of JSON) — catch that
in JS and resolve to a sentinel your C# side treats as "not logged in yet, skip silently",
never as an error to surface loudly on every poll tick.

Bonus: whatever interactive action the human takes on that page (approve/deny, in this case)
also runs inside the real webview, so any browser-native ceremony the endpoint later requires
(WebAuthn / Windows Hello, in this case, from a separate hardening task) comes for free — there
is no native "decide" call sitting on the C# side that would need to be taught how to drive
WebAuthn through a webview manually.

## Why this matters generically

This is the general answer to "our desktop agent needs to see/act on something that's
deliberately gated to humans-only" — a recurring shape across jengo-desktop tasks (see
[[jengo-desktop-datadir-override-repairengine-gap-658]] for a different generic-DI-wiring
gotcha in this same repo). Don't build a parallel native auth path; borrow the browser you
already ship.

## Windows Forms detail: NotifyIcon has no badge support

Unlike macOS dock badges, `System.Windows.Forms.NotifyIcon` has no built-in numeric badge.
The only way to show a count is to compose one yourself: `baseIcon.ToBitmap()` → draw a
circle + text with `Graphics` → `bitmap.GetHicon()` → `Icon.FromHandle(hIcon)`. That handle is
NOT owned/freed by disposing the returned `Icon` object (documented .NET behavior) — you must
p/invoke `DestroyIcon` on it yourself once you swap the tray icon again, or you leak one GDI
handle per icon-count change for the life of the process.
