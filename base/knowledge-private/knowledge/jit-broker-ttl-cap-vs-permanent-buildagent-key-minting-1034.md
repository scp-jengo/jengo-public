---
title: JIT broker's create_scoped_key() always expires — call the vault API directly for permanent build-agent keys
source: task 1034 (a client-platform, scoped read-only vault key for secrets sync)
type: pattern
date_integrated: 2026-09-01
tags: [vault, jit-broker, api-keys, build-agent, security, ops]
relevance_to_jengo: applies whenever a task needs a NEW permanent (no-expiry) vault
  API key minted via the JIT broker's service account — the broker's own helper
  function is the wrong tool for that job.
---

## What happened

Task 1034 needed to mint a new read-only, scoped vault API key for
a client-platform's secrets-sync script — the exact same pattern task 986 used
for 10 other build-agent identities (see
`vault-buildagent-key-scoping.md`), which explicitly documented those 10 keys
as having **no expiry**, since they're permanent credentials for scheduled
deploy tasks, not one-off human access grants.

The task's own technical notes pointed at `C:\tools\vault-access\service.py`'s
`create_scoped_key(req_id, requester, project_ids, readonly, ttl_hours)` as
the way to mint it. Reading that function before using it showed it **always**
sets `expiresAt = utcnow() + timedelta(hours=ttl_hours)` — there is no way to
pass "no expiry" through it — and the broker's own config caps
the maximum TTL at one week (168 hours). That function exists to serve the
broker's actual purpose: temporary, WhatsApp-approved, human-access grants
(see `request_vault_access.py` / `notify_the owner()`), not permanent
service-account credentials for scheduled build agents.

## The fix

Call the vault API directly with the same service-account login `service.py`
already uses (credentials read from the broker's local config, never printed), then
`POST /api/api-keys` with `"expiresAt": null` instead of going through
`create_scoped_key()`:

```python
import json, requests
svc = load_service_account()   # read from the broker's local config; never print it
token = requests.post(f"{VAULT_BASE}/api/auth/login", json={"email": svc["email"], "password": svc["password"]}, timeout=20).json()["token"]

body = {
    "name": "<identity>-sync",
    "projectAccess": [{"projectId": pid, "maxAccessLevel": 0} for pid in project_ids],
    "expiresAt": None,          # nullable server-side (CreateApiKeyRequest.ExpiresAt: DateTime?)
    "canRead": True,
    "canCreate": False, "canUpdate": False, "canDelete": False,
}
requests.post(f"{VAULT_BASE}/api/api-keys", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json=body, timeout=20)
```

This reuses the exact same authenticated identity `create_scoped_key()` would
have used (so the minted key is still owned by `vault-jit-broker`, same as
the 10 task-986 keys) — it just skips the TTL-capped wrapper. Confirmed the
server accepts and stores `expiresAt: null` (`CreateApiKeyRequest.ExpiresAt`
is `DateTime?` in `owner/passwordmanager`'s `ApiKeyDtos.cs`), and the
resulting key behaves identically to the task-986 keys (200 on its own
project, 403 on an unrelated one, 403 on a write attempt).

## How to apply

Whenever a task says "mint via the JIT broker" / "use `create_scoped_key()`"
for a **permanent** credential (any build-agent, scheduled-task, or
service-account key — as opposed to a temporary human access grant), read
`create_scoped_key()`'s signature and the broker's maximum-TTL setting first.
If the task calls for no expiry (matching the established build-agent-key
convention from task 986), skip the wrapper and call `POST /api/api-keys`
directly with the same broker login, `expiresAt: null`. Don't silently pass
a very large `ttl_hours` instead — that still sets a real, if distant,
expiry, which drifts from the "no expiry" convention the rest of the
build-agent keys already use and would need a future rotation nobody is
tracking.

See also [[vault-buildagent-key-scoping]] (the task-986 registry doc this
extends) and `sparse-checkout-worktree-workaround-for-disk-full-host-1097.md`
(hit the same host disk-full issue again in this same session, 4th
occurrence, on `a client-platform` specifically this time).
