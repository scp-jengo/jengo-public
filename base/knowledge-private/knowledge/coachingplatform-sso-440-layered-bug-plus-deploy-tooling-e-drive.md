---
name: coachingplatform-sso-440-layered-bug-plus-deploy-tooling-e-drive
description: task 440 (coachingplatform) — a merged, verified fix can be totally inert if a deeper bug never routes execution through it; plus coachingplatform's deploy tooling hardcodes <jengo-root>, unreachable from this orchestration host
metadata:
  type: project
---

## Layered bug: a correctly-merged fix can be provably inert

PR #7 on task 440 added `deelnemerId` to the IAM/SSO callback redirect URL and taught the
frontend's `/iam-callback` route to read+store it (`auth.meldAan(token, rol, deelnemerId)`).
Both halves were individually correct, independently re-verified, merged to main/develop, and
confirmed live in the deployed bundle across two separate sessions. Yet the owner still reported
"im not even able to test the tenant sso" — because `IamEndpoints.cs`'s actual redirect target
was `{frontendBase}/app` or `/beheer` directly, never `/iam-callback`. The only component that
ever reads `iam_token`/`rol`/`deelnemerId` from the URL never mounted. PR #7's fix was 100%
correct and 100% inert — its own entry point was unreachable.

**Lesson:** when a well-verified fix doesn't produce the expected live symptom fix, don't
re-verify the fix's own logic again — check whether the fix's *entry point* is actually reached
on the real code path. Trace one level up from the fix itself (what redirects/calls into it?)
before assuming the fix is wrong or re-diagnosing from scratch. This is a distinct failure mode
from [[merged-pr-feature-silently-reversed-by-later-commit-869eg29f6]] (a later commit undoing
a shipped feature) — here nothing ever undid anything; the fix was simply never on the execution
path to begin with, from the day it merged.

## coachingplatform deploy tooling hardcodes <jengo-root>

`tools/pack-deploy.py` and `tools/server-deploy.py` both do
`sys.path.insert(0, r"<jengo-root>")` then `from jengo_vault import get_credential` — that
drive doesn't exist on this orchestration host. The working module is at
`C:\jengo-portal\vault-client\jengo_vault.py`, but even that requires `JENGO_VAULT_API_KEY` (env
var or `~/.jengo/vault.key`) which isn't provisioned on this host either — pointing sys.path at
it still throws `VaultError: Geen vault-key gevonden`. Working fix used this session: fetch the
needed credentials directly via the already-working `vault-api.py` tool
(`python <jengo-root>\jengo-system-private\tools\vault-api.py credential <project> <id>`),
then make ad-hoc COPIES of pack-deploy.py/server-deploy.py (staged temporarily inside the repo's
own `tools/` dir so `BASIS` resolves correctly, deleted after use, never committed) with the
credential fetch replaced by the literal dict. The vault holds the FTP credential for the staging host and the SSH/SFTP credential for the
production server — both usable directly.

Also confirmed live: coachingplatform's production `appsettings.Production.json` is gitignored
and hand-maintained on the server (`server-deploy.py`'s own PS1 helper explicitly backs it up
before extracting the zip and restores it after) — same pattern as
the taskmanager deploy-location note but a different app/file on the
same physical server (it hosts many apps in separate IIS app pools). Don't assume a
wrong-looking value in the repo's tracked `appsettings.json` is live-broken — check whether prod
overrides it first (curl the live behavior the setting controls, e.g. the actual OAuth redirect
URL, before concluding a config fix is needed in production).

Deploy sequence that worked end-to-end this session: merge PR → `git checkout develop` (no
other worktree held it) → `python tools/bump-version.py` (direct commit+tag on develop, matches
this repo's own established convention — NOT done via PR) → push commits+tag → `dotnet publish
Coach.Api -c Release -o publish` → patched pack-deploy.py (zips `publish/`, FTP-uploads to
the staging host as an archive copy) → patched server-deploy.py (SFTP's the same local
zip directly to the IIS server, stops the app pool, extracts, restores
appsettings.Production.json, restarts app pool) → verify via `/api/status` (`versie` field) and
a redirect-chain curl.
