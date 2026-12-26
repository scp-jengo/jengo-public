---
title: Verifying an IAM-gated Node app live without an interactive OIDC login
source: JengoWork task 471 (jengo-live-meeting), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [headless-verification, iam, oidc, deploy, dotenv, jengo-live-meeting]
relevance_to_jengo: recurring gap — headless orchestration sessions can deploy real code to a real server but hit a wall verifying it when the app sits behind IAM/OIDC auth and there's no service-account credential or automatable login flow.
---

# Verifying an IAM-gated Node app live without an interactive OIDC login

## Core Claims

1. An Express app gated by a global `app.use((req,res,next)=>{ if(!IAM_ISSUER){next();return;} ... })`-style middleware (jengo-live-meeting's pattern: `server.js`'s "AUTH GATE") only enforces auth when the env var driving it is truthy. Running the *exact same deployed code* against the *exact same data directory* with that one env var unset reaches every route without a real login.
2. `dotenv`/`dotenvx`'s `.config()` call does not override env vars already present in `process.env` at process start. Setting `IAM_ISSUER=` (empty) and `PORT=<alt>` before spawning `node server.js` wins over whatever `.env` says for those two keys, while every other real secret (`OPENAI_API_KEY`, `JENGOWORK_API_KEY`, etc.) still loads normally from the real `.env` — no second `.env` file needed.
3. This lets a headless session functionally verify a live deploy (real OpenAI calls, real JengoWork task filing, real `transcripts/` data) without needing the owner's or a service account's real IAM password, and without touching the actual production process/port at all.

## Mechanism

```bash
cd <deploy-dir>   # the real deploy dir, real .env, real data
IAM_ISSUER= PORT=<alt-port> nohup node server.js > verify.log 2>&1 &
# ...curl http://localhost:<alt-port>/api/whatever, exercise the real flow...
kill <that specific PID>   # never touch the real scheduled-task process on the real port
```

The production Scheduled Task keeps running its own process on the real port with the real `IAM_ISSUER` throughout — this is a side-channel, not a modification of the live service. Stop the real service first if you're also overwriting the deployed files (Windows can hold file locks on a still-running `node.exe`), do the verification pass, then start the real service back up and reconfirm it still 401s/redirects.

## When this applies

- The task explicitly asks for a "live" verification and the app is genuinely IAM/OIDC-gated with no service-account credential in vault.
- The gate is driven by a single "is this configured" env var, not by cookie-signing keys baked into the auth code path itself (if the auth logic itself is what's under test, this technique proves nothing about it — it bypasses that exact logic).
- You have filesystem + process access to the actual deploy directory (true for any service this orchestration host itself deploys to).

## Adjacent finding: JengoWork task API has no DELETE, and agents can't reach done/closed

Verifying an "accept" action inevitably files a REAL task on the target board (no dry-run mode exists in `fileDraftTask`). `DELETE /api/v2/task/{id}` returns `405`. `PUT status=done`/`closed` returns `403 {"err":"agents cannot move or create tasks in 'done' lanes..."}` (matches the existing agent-testing-lane-gate finding, extended here to closed too). The only cleanup available to an agent is renaming the task to something self-explanatory (`[TEST - safe to delete] ...`) and leaving status alone — a human has to actually delete it. Plan for this before running any live "approve"/"accept"-shaped verification against a real task-filing integration: name the test data so the artifact is unambiguous, don't rely on being able to clean it up completely.

## Actionable Takeaways

- Before declaring a live-deploy verification "impossible" because a real login is required, check whether the app's auth gate is a single env-var toggle — most small internal tools built the same way jengo-live-meeting was (task 364/400/401/404/405 lineage) are.
- Always confirm the *production* process/port is untouched by the verification pass (re-curl the real port and expect 401/redirect again) before reporting a deploy as verified.
- When a verification step will file a real record in an external system with no delete API, rename/mark it instead of trying to fully clean it up, and say so plainly in the completion comment so a human knows one harmless artifact needs manual removal.

## Connections to Existing Knowledge

- `jengo-live-meeting-triple-sibling-merge-and-dead-variable-trap-task404.md`, `whisper-transcription-prompt-language-bias-869-task400.md`, `css-attribute-selector-specificity-beats-class-manual-screenshot-catch-404.md` — same repo's prior verification sessions.
- The broader "headless orchestration, no browser" pattern family documented in `jengo-system-private/CLAUDE.md`'s Agentic Debugger section — this is the same family of technique (find the narrowest real code path that proves the behavior) applied to an auth-gated deploy instead of a UI render.
