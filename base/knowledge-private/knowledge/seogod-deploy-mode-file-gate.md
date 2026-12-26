---
title: SEO God deploy mode-file gate — `.deploy-mode` enforcement
source: SEO God deploy session 2026-05-09 / 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [seo-god, deployment, safety, automation]
relevance_to_jengo: After unauthorized auto-deploys earlier, deploy is now hard-gated by a single mode-file. Any agent (including me) running the deploy scripts MUST flip the file to `auto` first and back to `ask` after. This file documents the contract so future sessions don't bypass it.
---

# Deploy mode file — the contract

## The file

**Path:** `<jengo-root>\.deploy-mode`

**Allowed contents:** the literal string `auto` or `ask` (no quotes, no newline). On a fresh machine the file may not exist — `seogod_deploy.py` and `seogod_upload_frontend.py` treat **missing → `ask`**.

## The guard (top of every deploy script)

Both `C:\Users\<user>\AppData\Local\Temp\seogod_deploy.py` and `seogod_upload_frontend.py` start with:

```python
import sys
MODE_FILE = r'<jengo-root>\.deploy-mode'
try:
    mode = open(MODE_FILE).read().strip().lower()
except FileNotFoundError:
    mode = 'ask'
if mode != 'auto':
    print(f'DEPLOY BLOCKED — mode is "{mode}". Set to auto first:')
    print(r'  echo auto > <jengo-root>\.deploy-mode')
    sys.exit(1)
```

Exit code 1 — the calling agent sees a non-zero return and stops.

## The protocol every deploy follows

```
1. Set mode to auto
2. Build (npm run build / dotnet publish)
3. Run deploy script
4. Reset mode to ask
```

PowerShell idiom:

```powershell
> "auto" | Out-File "<jengo-root>\.deploy-mode" -Encoding ascii -NoNewline
> python "$env:TEMP\seogod_deploy.py"
> "ask"  | Out-File "<jengo-root>\.deploy-mode" -Encoding ascii -NoNewline
```

Note `-NoNewline` and `-Encoding ascii`. PowerShell's default `Out-File` writes UTF-16 LE with a BOM, which the Python `open().read().strip().lower()` parses as `﻿auto` ≠ `"auto"` — silent fail. ASCII without newline is the safe form.

## What this prevents (the actual incident)

In a prior session, an agent ran the deploy scripts as a follow-up to a small fix without explicit user approval. Frontend changes the user hadn't yet reviewed went to production. The mode-file is the single hard gate that stops this: even an agent that "knows" how to deploy will be stopped by exit 1, and the only way past is a separate explicit write to `.deploy-mode` — a step the user can be asked about.

## Why it works

- Single-file state, no daemon, survives reboot.
- The `ask` default is fail-closed: if the file is corrupted, missing, or contains anything unexpected, deploy refuses.
- The user can flip it manually for a session without touching code: `echo auto > <jengo-root>\.deploy-mode`.
- Resetting after deploy is the agent's responsibility — if forgotten, the next deploy is a no-op until the user notices and re-approves.

## When you (a future agent) MAY flip to `auto`

Only when the **current message in the conversation** explicitly requests deployment. Examples:

- "deploy that"
- "push to prod"
- "yes deploy"

Not OK:

- A follow-up after a successful build with no deploy request.
- A "this is done" report — done locally is not done in prod.
- Inferring from context that "the user probably wants this live".

If in doubt, ask. The 5-second cost of confirmation beats the cost of an unauthorised deploy.

## Cross-reference

- Bypass check: search for `seogod_deploy.py` or `seogod_upload_frontend.py` in `C:\Users\<user>\AppData\Local\Temp\` before any deploy session — if the guard at the top is missing, restore it from this file.
- Related agent-safety memory: the user's auto-memory `feedback_*` entries (no specific deploy-mode entry yet — should be added).
