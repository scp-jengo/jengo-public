---
title: TaskManager MCP sidecar — end-to-end deploy + live verification recipe
source: TaskManager task 4435 (JengoWork board 3, <github-org>/taskmanager)
type: pattern
date_integrated: 2026-09-30
tags: [taskmanager, mcp-server, deploy, vault, node, verification]
relevance_to_jengo: mcp-server/ is the ONE piece of <github-org>/taskmanager the build agent never deploys (see taskmanager-mcp-http-caller-key-asynclocalstorage-4282-dup-of-4196.md) — any future MCP tool/schema change needs this exact manual sequence to actually reach prod, and there was no single doc walking it end-to-end.
---

# TaskManager MCP sidecar: deploy + live verification recipe

## Core Claims

1. Deploying `mcp-server/` to prod is a strict two-step local sequence, both run from the repo
   root of a worktree that has the change: `python scripts/server/sync-secrets-from-vault.py`
   (writes a gitignored local secrets file with the server credentials fetched from the vault) then `python _deploy_mcp.py` (SFTP-uploads `mcp-server/`, `npm install --omit=dev` on
   the server, stop/start of the sidecar's Windows service, IIS web.config `/mcp` proxy rule
   patch). `python _deploy_mcp.py --check` (no re-sync needed if already synced) is a
   safe read-only probe of current service health before touching anything.
2. On this orchestration host, `VAULT_API_KEY` is already an environment variable — the sync
   script's own three-way key resolution (arg / env / `.vault.key` file) finds it with zero
   setup. Don't assume a `.vault.key` file needs to be created first; check the env var exists
   before reaching for that fallback.
3. A `git push origin --delete`/branch-cleanup-style REST verification (curl + eyeball JSON) does
   NOT work for confirming an MCP fix landed live — the MCP protocol is JSON-RPC over
   Streamable-HTTP, not a plain REST GET. The only real live-verification method is a throwaway
   Node script using `@modelcontextprotocol/sdk`'s `Client` + `StreamableHTTPClientTransport`
   pointed at the live `/mcp` endpoint with a real API key, calling the actual
   tool (`get_task`/`list_tasks`/etc.) and inspecting `result.structuredContent`.
4. That throwaway verification script MUST live inside `mcp-server/` (or anywhere with its own
   `node_modules`/`package.json` on the resolution path) — Node's ESM resolver is relative to the
   importing file's location, not `cwd`. A script saved to `C:/temp/` and run with `node
   C:/temp/script.mjs` from inside `mcp-server/` still fails `ERR_MODULE_NOT_FOUND` for
   `@modelcontextprotocol/sdk` because Node looks for `node_modules` next to the *script file*,
   not the working directory. Copy the script into `mcp-server/`, run it, then delete it — do not
   commit it, it's a one-off probe.

## Architecture / Mechanism

Deploy order matters when a change touches the request/response contract shared with the API
(per 4282's own note): API first via the normal build agent, then this manual sidecar deploy.
For a pure `mcp-server/`-only change (like 4435 — new fields in the Zod output shape, no backend
change), there is no ordering constraint; the API already returns everything the new TaskShape
fields read (`description`, `risk` were already in the REST v2 task response before this task).

## Implications for Jengo

- Any future TODO/REVIEW session touching `mcp-server/index.js` should reuse this exact
  sequence rather than rediscovering it: sync secrets -> `--check` -> deploy -> throwaway
  live-verify script inside `mcp-server/` -> delete the script.
- The "prod sidecar manually redeployed and verified live" acceptance-criterion phrasing (seen
  verbatim on 4435) is a recurring pattern for this repo's MCP tasks specifically — treat it as
  a hard requirement, not optional polish, since the build agent structurally cannot do it.

## Connections to Existing Knowledge

- `taskmanager-mcp-http-caller-key-asynclocalstorage-4282-dup-of-4196.md` — documents WHY the
  deploy is manual/two-part (ordering hazard); this doc is the practical "how to actually run it" companion.

## Update 2026-10-16 (task 5523)

Claim 1 above (the build agent never deploys mcp-server/) is superseded: PR #443 made scripts/server/build-agent.py run _deploy_mcp.py after every verified deploy of main (it is on develop, so live only after the next develop -> main release). Claim 3/4 (a Node SDK client inside mcp-server/ is the only way to verify live) is also too strong: a plain-Python JSON-RPC client works. Details and recipes: [[taskmanager-5523-build-agent-syncs-mcp-sidecar-pr443-on-develop-not-live-until-release-plus-stdlib-python-mcp-client-and-scratch-board-recipe]].
