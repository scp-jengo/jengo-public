---
name: jengo-agi-ecc-salvage-cluster-source-unreachable-1959-1962
description: ECC-salvage cluster (JengoWork tasks 1959-1962) cites an E:\ reference path and a proposals/2026-09-ecc-integration/ doc that are both unreachable from this dev server on every ticket checked; also don't trust a specific cited number (e.g. "73 skills") without a local ground-truth check
metadata:
  type: project
---

## What's true across the whole cluster

JengoWork tasks 1959, 1960, 1961, and 1962 all originate from the same source material: a
2026-09-06 "ECC integration" salvage effort that cites `E:\projects\_reference\ecc-analysis\...`
(a drive/path that does not exist on this dev server) and `proposals/2026-09-ecc-integration/PROPOSAL.md`
(not present in any of the five repos under `<jengo-root>\`). Task 1959 confirmed this gap
first; task 1961 (this doc, 2026-09-07) independently re-confirmed both paths are still
unreachable, plus found the referenced "api-patterns skill" cited by 1959 also doesn't exist
anywhere.

**Why:** whatever machine originally ran the ECC analysis and wrote these tickets is not this
dev server, and nothing about the salvage effort was ever copied into a reachable repo.

**How to apply:** for any remaining/future ticket in this cluster, don't spend time re-searching
for the `E:\` path or the `proposals/` doc — treat them as confirmed absent and refine straight
from the ticket's own prose description instead. Drop any step that depends solely on inspecting
the unreachable reference (task 1959 dropped an "api-patterns merge" step for this reason; task
1961 dropped an "ECC dashboard recently-viewed" feature for the same reason).

## New this session (1961): a cited number can be wrong even when the concept is right

Task 1961's description cited "73 skills across three locations" as grounding for why a skill
catalog is needed. The general problem (skills scattered across locations, no catalog) is real
and independently verifiable. The specific number was not: a direct count on this dev server
found only ~60 skill files across two locations (`jengo-system-private/skills`: 29,
plugin-bundled `SKILL.md` files: 31) with the third cited location (`~/.claude/skills`, a
per-machine user directory) empty on this host.

**Why:** the "73" figure came from the same unreachable stocktake report
(`jengo-knowledge-private/reports/2026-09-06-skill-stocktake.md`, also confirmed absent locally)
that grounds the rest of the ticket — it's a number from a source this session can't audit, not
a locally-verified fact, similar in kind to the mockup-KvK-number problem on
[[ownernl-wp-theme-mockup-legal-data-untrustworthy-2940]] (a plausible-looking number
repeated in unreachable/unverifiable source material should not be treated as ground truth).

**How to apply:** when a ticket cites a specific count/metric from a report or file this session
cannot open, don't parrot the number into the refined spec's Problem/Done-when as if verified —
either verify it locally (as done here: a quick `ls`/`find` across the actual claimed locations)
or spec the deliverable to be self-correcting (here: "the indexer should report whatever it
actually finds, not target a specific count") so a stale/unverifiable number never becomes a
hard acceptance criterion.

## Generalizes beyond the ECC cluster (2026-09-07, task 2939)

The root fact here isn't ECC-specific: the `E:\` drive itself is not reachable from this dev
server, full stop — `ls /e/` and any `E:\...` path access hangs/fails regardless of which task
or source material cites it. Task 2939 (example.com privacy/cookie pages, sourced from a
"PageReady-scan + trycited-check" report at `<jengo-root>\pageready-scan-*.txt`) hit the
identical unreachable-path wall, completely unrelated to the ECC integration effort. Confirmed
independently this session: `ls -la /e/` → "cannot access '/e/': No such file or directory";
`ls "<jengo-root>\"` → same.

**How to apply (broadened):** treat ANY task that cites an `E:\...` path as source material —
not just the ECC cluster — as citing an unreachable reference on this host. Don't spend time
probing it; verify the task's actual deliverable against live/local ground truth instead (e.g.
for 2939, live-curling the shipped pages and footer rather than trying to open the cited scan
report) and note in the completion comment that the cited source path was unreachable so the
verification method differs from what the ticket assumed.

## Second missing-proposal cluster, different proposal, same fix (2026-09-16, task 3516)

Not every "cited PROPOSAL.md is missing" case is the ECC cluster specifically — task 3516
(JengoWork board 47, jengo-i18n CLI check-command) cited `jengo-knowledge-private/proposals/
2026-09-i18n-standard/PROPOSAL.md sectie 7`, a completely different, unrelated proposal. That
path does not exist either (`jengo-knowledge-private/proposals/` has no `2026-09-i18n-standard`
directory — confirmed by listing the whole `proposals/` tree). This is not an `E:\` drive issue
(the broadened lesson above) — it's a `jengo-knowledge-private/proposals/...`-relative path that
was apparently never written to disk at all, on a completely unrelated initiative (an i18n
tooling standard, not ECC).

**How to apply (further broadened):** treat ANY cited `PROPOSAL.md`/report path under
`jengo-knowledge-private/` that doesn't resolve on `ls`/`find` the same way as an unreachable
`E:\` path — don't keep searching for it, refine from the ticket's own prose. **New wrinkle
found here:** when the missing-proposal ticket is one of a same-day NUMBERED SIBLING CLUSTER
(3516 was one of 3515/3517/3518/3519/3520/3521, all citing the same missing proposal), the
sibling tickets' OWN description text often carries real, concrete spec detail that the missing
proposal would have contained — task 3515's description alone gave the exact catalog file
shapes (`en.json`/`nl.json`/`.meta/nl.json` with `sourceHash`/`status`/`engine`/`translatedAt`)
needed to write 3516's Done-when/How-to-test with real specifics instead of vague placeholders.
Read every sibling in the cluster before concluding the missing-proposal gap forces a shallow
spec — it usually doesn't.

## Connections

- [[ownernl-wp-theme-mockup-legal-data-untrustworthy-2940]] — same pattern, different
  domain: don't trust a specific fact from unreachable/unverifiable source material without an
  independent check.
