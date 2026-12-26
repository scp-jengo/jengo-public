---
title: A GitHub repo rename can break `git fetch origin` outright, and a stale cached ref reads as verified-against-origin
source: task 869efueu5 (whatsapp-bridge, 2026-08-09, refinement session)
type: discovery
date_integrated: 2026-08-09
tags: [refinement, git, github-rename, freshness-check, whatsapp-bridge]
relevance_to_jengo: extends the clickup-refinement skill's Phase 2 "freshness pre-check" — that check assumes `git fetch origin <branch>` succeeds; it can fail outright after a repo rename, and the failure mode is easy to miss
---

# `git fetch origin` can fail outright after a GitHub rename — and the cached ref looks live

## Core Claim

`owner/whatsappbridge` was renamed to `owner/whatsapp-bridge` on GitHub on
2026-08-09 (same day as this refinement session; see
[[whatsapp-bridge-vs-whatsappbridge-repo-name-trap]] for the naming-trap history). GitHub renames
normally 301-redirect `git clone`/`fetch`/`push` over HTTPS transparently — but the *existing*
local checkout's `.git/config` still had `origin` pointing at the literal old URL
(`https://github.com/owner/whatsappbridge`), and running `git fetch origin master` against
it failed hard:

```
fatal: repository 'https://github.com/owner/whatsappbridge/' not found
```

This is NOT the graceful "old remote still resolves via redirect" behavior a rename normally gives
you — whatever combination of rename timing / hyphenation change / branch restructuring happened
here broke it outright. The dangerous part: the *previously cached* `refs/remotes/origin/master`
in that same local repo was still present and readable (`git log origin/master` worked, showing a
commit from days earlier) — so a script that does `git fetch origin; git log origin/<branch>`
without checking the fetch's exit code will silently verify claims against a **stale snapshot from
before the rename**, while looking exactly like a correctly-executed freshness check.

## Why This Matters for the Refinement Skill

`skills/clickup-refinement.md` Phase 2's "Freshness pre-check" block prescribes exactly
`git fetch origin <branch>; git rev-list --count HEAD..origin/<branch>` before trusting any
Explore-agent claim about repo state. That block implicitly assumes the fetch succeeds. On this
task, an Explore sub-agent's investigation (correct in every other respect, independently
re-verified against the true live branch afterward) was working off this exact stale cached ref
without either of us initially noticing the fetch itself had failed — the sub-agent's transcript
described "local checkout 7 commits behind origin/master" as though it were live-verified, when
`origin/master` was actually a snapshot frozen before the rename, and the repo's real current
state (fetched via explicit URL) was on a completely different default branch (`main`) with a
`develop` branch that didn't exist in that stale snapshot at all.

## Fix Pattern

Don't trust `git fetch origin <branch>` silently — check its exit code / stderr for
`fatal: repository ... not found` specifically (distinct from a normal network error or auth
failure). If it fails with that message, suspect a rename and confirm via
`gh api repos/<owner>/<repo> --jq '{name,full_name,default_branch}'` using the CURRENT name
guessed from context (ClickUp board name, project docs) rather than the name in the stale local
remote config. Once the new name is confirmed, fetch the live content **without editing the base
repo's persisted remote config** (base repos must not be mutated outside a worktree per hard rule
5):

```bash
git fetch https://github.com/<owner>/<new-repo-name>.git <branch> --depth=50
# populates FETCH_HEAD and updates any matching remote-tracking refs; safe, non-destructive,
# no `git remote set-url` needed
```

Then re-run the freshness comparison against the freshly fetched ref, not the stale
`origin/<branch>` that predates the rename.

## Connections to Existing Knowledge

- [[whatsapp-bridge-vs-whatsappbridge-repo-name-trap]] — the underlying rename event and the
  now-corrected "which name is real" history.
- [[whatsappbridge-trunk-branch-is-master]] — the branch-structure fact this same rename also
  invalidated (repo gained a `develop` branch and switched default from `master` to `main`).
- `knowledge/refinement-local-checkout-stale-vs-origin-for-merged-pr.md` — the general "local
  checkout can be stale, always check origin" lesson this incident extends: it turns out "check
  origin" itself has a failure mode when origin has moved.
- `knowledge/whatsappbridge-history-sync-debug-logs-invisible-in-production.md` — same repo, same
  general "our production logging can't answer this question" class of gap that task 869efueu5's
  refined Done-when directly targets (Information-level rolling file log). That doc's own
  Actionable Takeaway ("audit other NoiseProcessor.cs/WhatsAppClient.cs LogDebug calls") is
  effectively fulfilled by 869efueu5's refined scope.

## Actionable Takeaway

Add an explicit "fetch failed → check for a rename before treating this as a network blip" branch
to the refinement skill's Phase 2 freshness pre-check (done — see the skill's Phase 2 update from
this session). Any repo that has recently changed ClickUp-board-name casing/hyphenation, or whose
`internal.yaml` `github`/`local_path` fields look freshly edited, is a candidate for this trap.
