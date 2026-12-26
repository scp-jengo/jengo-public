# Deploy script's destContentPath can silently drift from the live IIS site's real physicalPath

## What happened (a password-manager backend, 2026-08-19)

While verifying whether a security fix could be safely deployed, the publish script's `$destContentPath` pointed at `C:\inetpub\<old-site-name>\backend`.
The live IIS site (checked via `Get-Website | Select PhysicalPath` over SSH) actually served from a differently named sibling directory under `C:\inetpub\`.
The old directory still existed on disk (so `msdeploy` would not even error) but was not wired to anything.

Running the deploy script as originally written would have `msdeploy sync`'d into a dead folder,
exited 0, printed "Backend deployed successfully!", and the live site would have kept serving the
old build, with **zero error signal**. A PR description on the same branch claimed the fix had
already been "live-verified after deploying"; a fresh, direct test against the real site showed
the bug it was meant to fix was still present, i.e. that deploy silently went nowhere.

## Why this happens

Site folders get renamed/reorganized over a project's life (e.g. `site` becoming `site.example.com`
to match the domain) without anyone updating the deploy script's hardcoded path constant. Nothing
checks the two stay in sync: `Test-Path $destContentPath`-style guards at the top of these scripts
only validate the *source* build output and credentials file, never the destination.

## Rule

Before trusting ANY `msdeploy`/rsync/scp-style deploy script's success as proof the live site
changed, independently confirm the destination path actually matches what's serving traffic:

```powershell
Import-Module WebAdministration
Get-Website | Select-Object Name, PhysicalPath, State
```

(via SSH/paramiko if the target is remote). If the script's `$destContentPath`/equivalent constant
doesn't match, fix it before running, and flag it: it means the PREVIOUS deploy(s) using that script
may also have silently no-op'd, so don't trust an old PR/comment's "deployed and verified" claim over
a fresh direct check against the live site.

## Related: reading a live SQLite DB via SSH needs the WAL/SHM files too

Confirmed in the same session: a plain `Copy-Item` of just `foo.db` from a live ASP.NET Core app
using SQLite in the default (non-`PRAGMA journal_mode=DELETE`) mode silently omits any rows
committed since the last checkpoint: they live in `foo.db-wal` until SQLite consolidates them.
A query against the file-only copy returned 6 rows; copying `.db` + `.db-wal` + `.db-shm` together
and running `PRAGMA wal_checkpoint(FULL)` on the copy surfaced the real, current 21 rows including
the exact record being searched for. Always copy all three files together for a live snapshot read,
even when the target `.db` file alone looks complete and the query runs without error.

## Update: a surgical live-only fix leaves the git-tracked source file as a time bomb

A follow-on review session (an SMTP configuration task) independently verified the fix with a direct
protocol-level check, but a genuine discrepancy also surfaced: an earlier comment claimed the
git-tracked production config overlay had been updated locally with the real settings, "deliberately
left uncommitted". The file's mtime (unchanged since the original `git clone`) and its content
(still the empty-value, placeholder scaffold) proved that edit never actually happened in this checkout.
What DID happen, correctly: recognizing the stale-`destContentPath` bug this doc describes, the session
pulled the LIVE config via `msdeploy`, merged in only the corrected fields, and pushed that back directly,
bypassing the git-tracked overlay path entirely, since overlaying the repo's stale config (missing several
live settings) onto production would have actively broken other live settings.

This was the right call in the moment, but it leaves a landmine: the repo's overlay file is now the
DECLARED source of truth for the next deploy while being silently out of sync with production for exactly
the fields that were fixed. If someone later fixes the stale `$destContentPath` WITHOUT also updating the
overlay, the very next deploy will sync the placeholders straight onto the now-correct live config,
reverting the fixes with zero error signal: same blast pattern as the original bug, one layer deeper
(destination now correct, payload now wrong). The "right" long-term fix is NOT to commit real secrets into
the tracked file (vault only, placeholders in code) but to change the deploy script to inject secrets from
the vault/env vars at deploy time, the same pattern the same file already uses for its signing and
encryption keys. **Whoever fixes the destContentPath bug should fix this in the same PR.**

**Verification technique note:** rather than trusting a prior comment's claim, verify the mailbox
credential with a live SMTP AUTH handshake (`smtplib`: `starttls()` then `login()` with the credential
fetched from the vault at call time, never printed). It raises on bad credentials, so it proves the
credential is real and correctly configured without sending a real email or needing app-level access.
This is the SMTP-credential sibling of the other "verify without a browser" probes (WP REST role probes,
SignalR negotiate-endpoint auth checks, etc.).

## Broader pattern: tightening an authz check is a migration, not just a bugfix

Also confirmed here: an access check silently fell back to broader user/admin-level permissions for
API-key-authenticated requests instead of using the key's own per-project grants. The code fix was small
and easy, but auditing showed that **every currently active API key** relied on that exact fallback to
reach projects outside its own explicit grants. Deploying the correct, narrower check as-is would have
immediately broken real, working automations across multiple projects and people, with no warning. When a
fix narrows what an already-issued credential/token/key can do, always audit the full *current* usage of
that credential type against the *new* rule before deploying: "the code is more correct now" and "nothing
currently relying on the old behavior breaks" are two separate claims, and only checking the first one is
how a correct security fix becomes an outage.
