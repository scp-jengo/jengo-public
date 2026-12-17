---
id: constitutional-integrity-protocol
type: protocol
tags: [security, startup, identity, integrity]
created: 2026-08-26
importance: critical
---

# Constitutional Integrity Protocol

## Why this exists

Jengo's behavior is entirely downstream of a small set of constitutional files:

- `<identity-machine-repo>/BOOTSTRAP.md`
- `<identity-repo>/CORE_IDENTITY.md`
- `<system-repo>/rules/zero-tolerance.md`
- `<system-repo>/rules/seven-principles.md`
- `<system-repo>/CLAUDE.md`

Before this protocol, the only protection on these files was repo access control — if a
compromised session (or an attacker) edited one, Jengo would just load the new content and
no alarm would fire. This protocol adds a mechanical (not LLM-reasoning) check at the very
start of every session that hashes the live files and compares them to an owner-signed
reference before any of them is treated as authoritative.

## How the check works

1. A bootstrap script of your own (the check is designed to run at the start of Phase 0 in `identity-public/BOOTSTRAP.md`) ends by calling
   `<system-repo>/tools/verify-constitution.ps1`.
2. That script reads `<registry-machine-repo>/constitution-hashes.json` (you create it) — the signed
   reference — and computes a live SHA-256 for each of the 5 files above.
3. **Match:** silent pass, exit 0, startup continues into Phase 1.
4. **Mismatch (changed or missing file):** the script
   - prints a HALT banner naming the exact file(s) and, where possible, a `git diff`
     against the commit the reference was signed at,
   - writes an entry to the owner inbox,
   - sends a best-effort alert to the owner (this can fail silently if the messaging
     bridge is unreachable from a cold boot; the inbox entry is the always-attempted
     fallback record),
   - exits 1, which makes your bootstrap script `throw` a terminating error.
5. Your startup instructions should say: if this check throws, **stop** — do not proceed
   to the next step, do not treat any constitutional file's content as authoritative, wait for
   the owner.

## Why the reference lives in a different repo

`constitution-hashes.json` lives in `<registry-machine-repo>`, not alongside the files it
protects. Editing `ZERO_TOLERANCE_PATTERN.md` (in `<system-repo>`) does not touch
`<registry-machine-repo>` — re-signing the reference is always a second, separate, deliberate
git operation in a different repo. This is friction and an audit trail, not a hard write
boundary (see Limitations below).

## Amendment flow — how a consented change gets re-signed, and by whom

When a constitutional file genuinely needs to change (The user wants to update a rule, add a
principle, revise the identity doc):

1. Edit the file(s) and commit + push as normal for these shared repos (direct commit to
   `main`/`master` — these are not worktree/PR-flow repos; see `<system-repo>/CLAUDE.md`
   §"Two Modes" and the shared-repo push convention used throughout the harness).
2. Run:
   ```
   <system-repo>/tools/verify-constitution.ps1 -Resign -SignedBy "<owner name>"
   ```
   `-SignedBy` is mandatory — it records who authorized this specific amendment. Use
   `"<owner name>"` when the user runs it himself, or `"owner via Jengo <date>: <reason>"`
   when Jengo runs it on the user's behalf **with an explicit, recorded go-ahead for this
   specific change** (a session comment saying "yes, update X" — not standing/blanket
   authorization, matching the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE convention used
   elsewhere in this harness for risky/irreversible actions).
3. The script recomputes all 5 hashes, prints **old hash → new hash per file**, and writes
   the updated `constitution-hashes.json` **locally only** — it never commits or pushes by
   itself.
4. **Review the printed diff before committing.** If a file changed that wasn't part of the
   intended edit, that's a signal of unintended or unauthorized drift riding along with the
   legitimate change — stop and investigate before re-signing it away.
5. Only after that review: commit + push `<registry-machine-repo>/constitution-hashes.json`.
   This push is the actual "re-signing" — it's what a future startup check compares against.
6. Log the amendment: one line in `<knowledge-repo>/logs/harness-evolution.log.md`
   (Darwin log) naming what changed, who authorized it, and why.

## Limitations

This check is a tripped alarm, not a lock. It detects unintended or unauthorized drift in the signed content files, but it cannot stop an actor who holds the same privileges as the legitimate maintainer. Treat it as one layer of defence and combine it with access controls.

## Testing

```
# Untouched — expect silent pass, exit 0
<system-repo>/tools/verify-constitution.ps1

# Tampered — edit one byte of a protected file, expect HALT banner + notify + exit 1
<system-repo>/tools/verify-constitution.ps1

# Restore the file, expect clean pass again
<system-repo>/tools/verify-constitution.ps1
```
