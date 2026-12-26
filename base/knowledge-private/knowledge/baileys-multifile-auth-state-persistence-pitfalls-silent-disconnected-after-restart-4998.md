---
title: Baileys multi-file auth state - persistence pitfalls behind "resume fails silently after a restart" (WhatsApp bridge, task 4998)
source: JengoWork task 4998 (WhatsApp Bridge, board 45), refinement session 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [whatsappbridge, baileys, auth-state, persistence, needs-qr, silent-failure, refinement]
relevance_to_jengo: any task about a WhatsApp session that "disconnects after a restart with no QR" - read this before blaming WhatsApp or re-scanning blindly
---

# Baileys multi-file auth state: persistence pitfalls behind a silent resume failure

## Core Claims

1. Task 4998: session 94e81b67's `baileys-auth/` stopped updating on 14 Sep while the live connection kept working from memory; the 5 Oct app pool recycle could not resume (stale keys), and the session showed only "disconnected" - no QR, no error. Root cause was NOT proven in the refinement session: prod was unreachable (see Claim 6), so live evidence became step 1 of the spec.
2. `@whiskeysockets/baileys` 6.7.24 `useMultiFileAuthState` (verified by reading the published tarball) has four properties that can each produce this symptom: (a) `writeFile` is non-atomic (truncate then write), so a kill mid-write leaves a torn file; (b) one `async-mutex` per file path is released only in `finally` AFTER the awaited write - a write that hangs (never rejects) blocks every later write to that file forever, silently; (c) `readData` catches ANY error (torn JSON, EBUSY) and returns null, and `creds = (await readData('creds.json')) || initAuthCreds()` silently turns that into brand-new unregistered creds; (d) `saveCreds` returns a promise nobody awaits in the sidecar, so a rejected write only becomes an `unhandledRejection` line on stderr.
3. `creds.json` legitimately stays untouched for days in steady state (it is rewritten only on `creds.update`: connect/routingInfo, pre-key uploads, account sync). Signal ratchet state lives in `session-*.json`/`pre-key-*.json`. So "creds.json is old" alone is NOT proof of a persistence bug; the discriminator is whether the session-*/pre-key-* files are also stale while messages flowed.
4. The bridge's own code hides the failure: `baileys-sidecar/index.js` on `loggedOut` just returns (no socket restart, so Baileys never starts a pairing flow and never emits `qr`); `BaileysEngine.HandleLine` ignores the `loggedOut` flag of the `disconnected` event; `WhatsAppBridgeService.RestoreSessionAsync` hooks `QRCodeReceived` but only stores the QR - it never sets `qr_pending` - and its `Disconnected` handler only ever writes `disconnected`. The frontend status type has no `needs_qr`.
5. The sidecar `shutdown` command (called by `BaileysEngine.DisposeAsync`, comment says "so Baileys can flush creds") sets a flag, ends the socket and `process.exit(0)` after 200 ms - it awaits nothing, so an in-flight creds write can be cut off. IIS app pool recycle goes through this path.
6. Operational: the production host could not be read in this session (connector failed, SSH credential rejected after one attempt, no retries, to avoid tripping an SSH auto-block).

## Key Relations

- Merging to `develop` on whatsapp-bridge auto-deploys and recycles prod within the hour ([[whatsappbridge-jwt-key-vault-3300-plus-auto-deploy-merge-risk]]), so every deploy is also a resume test; a fix here carries real risk to live sessions.
- The monitor alert dispatcher sends alerts over WhatsApp itself ([[whatsappbridge-watchdog-self-alert-blind-spot-853]]): fine for "connected but persistence failing", useless for "needs QR". A non-WhatsApp channel (`tools/heartbeat` ntfy) is the standing answer for the second case.
- `ConnectedAt` is only set in `InitializeSessionAsync`, not in `RestoreSessionAsync`, so "connected since 07-09" in a ticket means "paired on 07-09", not "no restart since" - do not read it as an uptime figure.

## Implications for Jengo

- On "session disconnected after restart" tasks, first compare mtimes of ALL files in `baileys-auth/` against message traffic, then grep the API log (sidecar stderr is forwarded as `[baileys-sidecar] ...`) for `unhandled rejection`/EPERM/EBUSY, before concluding WhatsApp revoked the device.
- Never fix this by deleting `baileys-auth/`; rename it aside (forensics, and a false-positive 401 must stay recoverable).
- When a vault SSH credential is rejected, stop after one attempt on a prod host and say so in the ticket; parse credential output as JSON and never print any part of it.

## Actionable Takeaways

- Spec for the fix lives on task 4998 (atomic writes + logged retries + flush on shutdown; `loggedOut` -> `needs_qr` with QR and renamed auth folder; warning when a write fails/hangs > 10 min).
- Verify the hung-mutex hypothesis by wrapping `saveCreds`/`keys.set` with a timeout and a last-success timestamp, not by guessing.
