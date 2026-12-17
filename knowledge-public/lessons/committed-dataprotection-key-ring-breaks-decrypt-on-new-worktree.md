---
title: A committed DataProtection key ring plus an encrypted dev database breaks decryption on any new worktree or machine
type: pattern
tags: [aspnetcore, dataprotection, git, worktrees, verification]
---

# Committed key ring and encrypted dev DB

## The problem

Several sessions on one repo hit `CryptographicException: The payload was invalid` when calling an endpoint that decrypts a field, against a freshly checked-out worktree. Each logged it as a "pre-existing environment problem" and worked around it without finding the cause.

## Root cause

The ASP.NET Core DataProtection key ring (`data/dp-keys/*.xml`) and the encrypted dev databases were committed to git, despite `.gitignore` listing the database files (someone force-added them). Every new worktree therefore checks out a key XML that was protected (Windows DPAPI by default, user or machine scoped) by whoever's account generated it, plus a database encrypted with that key. On any other machine or account, DPAPI cannot unprotect the key, so `Unprotect(...)` throws on the first encrypted field, even though the app starts, the build is clean, and every endpoint not touching encrypted data works.

## Workaround for verification

Before `dotnet run` in a new worktree: delete the key XML files and the tenant database files (and any seed-generated settings files), then run: a fresh locally valid key is generated and the database reseeded. Restore the committed files with `git checkout -- data/` and delete newly created untracked files before committing, so you do not ship test data.

## Real fix

Untrack the key ring and databases (`git rm --cached`, add real ignore rules) and let a fresh clone reseed locally. This is repo hygiene that deserves its own reviewed PR.

## Generic lesson

Any repo that persists DataProtection keys to the file system and commits that directory shows this symptom on every fresh clone on a different account. If `The payload was invalid` appears right after `git worktree add`, run `git ls-files <data-dir>` for a tracked key ring or database before chasing other explanations.
