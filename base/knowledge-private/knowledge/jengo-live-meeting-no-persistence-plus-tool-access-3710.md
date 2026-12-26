---
title: jengo-live-meeting has zero persistence layer and its AI tool-calling layer already has unrestricted filesystem/shell access
date: 2026-09-19
task: 3710 (JengoWork board 6)
---

## What was found

Refining task 3710 ("add an API key so an external program/AI agent can fully
control the meeting tool") required an Explore pass over
`<jengo-root>-live-meeting`. Two structural facts surfaced that aren't
captured anywhere else in the existing jengo-live-meeting knowledge notes and
matter for ANY future task on this repo, not just 3710:

1. **No persistence layer exists at all.** `package.json` only depends on
   `dotenv, express, multer, openai, ws` — no DB, no ORM, no SQLite file, no
   migrations directory. All state is either in-memory (`const rooms = new
   Map()`, `server.js:214`) or flat files on disk under `transcripts/`. There
   is no per-user record anywhere: the OIDC session's `req.user`
   (`{sub, email, name, exp}`) is decoded fresh from the signed `jm_session`
   cookie on every request (`server.js:88-127, 172-179`) and never persisted.
   Any future feature needing durable per-user state (API keys, settings,
   preferences, usage history) is greenfield infrastructure work for this
   repo, not an extension of something that already exists — scope and
   effort estimates should account for that.

2. **The AI assistant's tool-calling layer is powerful: it can reach the
   filesystem and run commands for any already-authenticated human.** That
   is not new risk introduced by task 3710's API-key request; it is the
   existing capability a logged-in browser session has. The structural
   lesson: when an assistant with shell/file tools sits behind a single
   authentication gate, that gate (and any new key type added next to it)
   is the only barrier, so a key must be treated as equivalent to a full
   login. That is why 3710's refined spec frames "leaked key = leaked login"
   rather than trying to scope key capability down: secure key lifecycle is
   the request, not narrower scoping. Worth keeping in mind for any
   security-hardening pass on this repo.

## Where this connects

- Builds on the existing `iam-gated-node-app-live-verify-via-side-port-env-override.md`
  note (IAM_ISSUER-gated auth confirmed env-var-toggle) — this note adds the
  "and once past that gate, the AI tool layer has full host access" detail.
- Relevant to any future jengo-live-meeting task touching accounts, settings,
  API keys, or sandboxing the assistant's tool execution.
