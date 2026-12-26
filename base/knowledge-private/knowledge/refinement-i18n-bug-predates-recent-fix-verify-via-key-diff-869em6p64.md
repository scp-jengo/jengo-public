---
title: i18n bug ticket reporting a symptom a same-repo predecessor already fixed days earlier — verify via key-diff + text-node extraction, not just file-existence
source: task 869em6p64 (a client Insights, ClickUp refinement session)
type: pattern
date_integrated: 2026-08-19
tags: [clickup-refinement, i18n, a client-platform, verification, false-premise-check, stm]
relevance_to_jengo: Extends the existing "same-day cross-repo fix can predate the ticket itself" refinement pitfall to a same-repo, multi-day variant, and documents a concrete headless technique (no Playwright needed) for conclusively verifying an i18n seed-content bug is or isn't currently reproducible.
---

# i18n bug ticket predates its own recent fix — verify via key-diff, not file-existence

## Core Claims

1. A freshly-created backlog ticket can describe a symptom that a **same-repo** predecessor task already fixed **days** (not just hours/same-day) before the new ticket was filed — the existing pitfall in `clickup-refinement.md` only names the same-day/cross-repo variant explicitly.
2. For an STM (Simple Translation Manager) seed-content gap specifically, "does file X exist" or "was PR #N merged" is not sufficient verification — the correct check is whether every `bi_stm()`/`stm()` call site the reported page actually reads is present as a key in the seed array, for every language the ticket names.
3. This is mechanically cheap to verify without a browser: diff the call-site keys against the seed-file keys, then separately curl the live page and extract visible (non-script) text nodes containing Latin characters to catch anything the diff missed (hardcoded literals never wrapped in `bi_stm()`, or template file not covered by any seed file).

## Key Concepts

- **Call-site/seed-key diff**: `git grep -oE "stm\('[a-zA-Z0-9_.]+'" <PageComponent>.tsx` gives every key the component reads; `git grep -oE "'<key>' =>" <seed-file>.php` gives every key the seeder writes. `comm -23` (sorted, deduped) between "used" and "seeded" yields exactly the unseeded keys actually reachable from that page — zero speculation, no need to guess which of hundreds of `rf.*` catalog keys matter.
- **Visible-text-node extraction**: strip `<script>`/`<style>` blocks from a curl'd page, regex `>([^<]+)<` for text nodes, filter to ones containing 3+ Latin letters. Catches hardcoded literals that bypass the translation mechanism entirely (never would show up in a key-diff since there's no key to diff).
- **MSYS `/tmp/` trap recurrence**: `python -c "open('/tmp/x.html')"` on this host resolves to a literal, different, non-existent path — always write/read at a `C:/...` path shared between the Bash producer and the Python consumer (already documented, reconfirmed here).

## Architecture / Mechanism

a client Insights' STM i18n rollout runs in numbered "rounds" per ClickUp task (e.g. 869ejdqtw round 1-4), each shipping as its own PR, each round typically fixing a gap the *previous* round's live QA found (PHP SSR fixed in round 2, but the same component's React client-side soft-nav re-render read from an entirely separate, initially-unseeded `rf.*` catalog — round 4's actual fix). Once round 4 lands, the seed file's own header comment documents which keys/pages it now covers and which are intentionally still manual-only. This makes the CURRENT state fully re-derivable by reading the seed file's own scope comment plus a key-diff — no need to trust or re-derive tribal knowledge about which round fixed what.

## Implications for Jengo

- When a bug ticket's own "Technical notes" name a specific PR/task as root cause, check that PR's *current* file state on `origin/<branch>` before assuming it's still accurate — a later round on the SAME task ID can have already superseded it, even without the new ticket referencing that later round at all.
- Always pull `date_created` on the new ticket and `git log --format=%ad` on the file(s) the ticket blames, not just "was there a fix" — a multi-day gap (not just same-day) is still squarely "this predates its own fix," just a less obvious version of the existing pitfall.
- For this specific codebase (a client-platform theme `inc/bi-*-i18n*.php` seed files), the reusable one-liner to check full key coverage for a page component is:
  ```bash
  comm -23 <(git show origin/develop:<PageComponent>.tsx | grep -oE "stm\('rf\.[a-zA-Z0-9_.]+'" | sed "s/stm('//;s/'$//" | sort -u) \
           <(git show origin/develop:<seed-file>.php | grep -oE "'rf\.[a-zA-Z0-9_.]+' =>" | sed "s/' =>//;s/^'//" | sort -u)
  ```
  Empty output = full coverage for that component.

## Connections to Existing Knowledge

- Generalizes `refinement-same-day-cross-repo-fix-predates-bug-ticket.md` (869egc2d1) from same-day/cross-repo to multi-day/same-repo.
- Same STM-seed-verification family as `headless-verify-wp-stm-seed-idempotency-via-fakewpdb-stub.md` and `a client-i18n-followup-chain-shared-block-at-scope-boundary-869ek3x2t.md` — this entry adds the "is the reported bug even still live" pre-check that should run *before* reaching for a FakeWpdb harness (which is for verifying a NEW seed's insert logic, not for checking whether an EXISTING seed already covers the reported gap).
- Related to `write-tool-tmp-vs-bash-tmp-divergence.md` (MSYS `/tmp/` trap, reconfirmed here for Python `open()`).

## Actionable Takeaways

- Before drafting a refined spec for any "page X doesn't translate to language Y" ticket on a client-platform, run the key-diff + text-node-extraction check against the live test server FIRST. If it comes back clean, don't draft an implementation spec — post a reconciling comment with the merge-date evidence and move to `testing` (verified-passed disposition per the LOW-END BLIND SPOT branch), not `refined`.
- Digit localization (Arabic-Indic vs. Western numerals) surfaced as a genuinely open, unresolved product question distinct from the translation-content bug — worth remembering as a recurring unresolved item on this codebase if it resurfaces on a future ticket.
