---
title: Design Intelligence taste retrieval (task 4828) and the Jengo Knowledge API facts it relies on
source: task 4828, <github-org>/design-intelligence PR #2 (JengoWork board 85)
type: tool
date_integrated: 2026-10-12
tags: [design-intelligence, jengo-knowledge, taste-model, cache, windows, python]
relevance_to_jengo: Every design generation/critique on board 85 starts from this module; the API facts and the traps below are not visible in the code.
---

# Design Intelligence taste retrieval (4828)

## What exists
`design_intelligence.taste` in `<github-org>/design-intelligence` (default branch `develop`; board 85 had no repo until
task 4829 created it). Standard library only. `TasteRetriever.get_context(project, page, section, purpose)` returns a
compact prompt block plus a fingerprint. Sources: the living taste model (a client project
`design-taste-model-the owner.md`, file 527) and optional `design-dna-<project>.md` files, both in Jengo Knowledge.
Docs: `docs/taste-model-retrieval.md` in that repo.

## Design decisions worth keeping
1. **Four layers, scope per level.** stable taste / project rule / section decision / one-off. A rule applies when every
   level it pins down (project, page, section) equals the request's level. One-off feedback needs project + section.
2. **Unclassified content is skipped with a warning, never defaulted to stable taste.** File 527 is prose with no layer
   markers; a new heading appearing in the living document would otherwise silently become "personal taste" and
   overgeneralize. A JSON spec classifies 527; Design DNA files use heading names (`Page: x`, `Section: y`) and
   `<!-- di: ... -->` directives.
3. **Cache keys carry the Knowledge version**, a version check is trusted for a TTL, and a missing optional file is
   cached too (negative cache). Without the negative cache every design call re-ran a name search for a DNA file that
   does not exist yet; the cache tests caught it, not review.
4. **Deterministic output** (no timestamps/versions in the text) so it is also a stable provider-prompt-cache prefix.
5. Honest numbers: a hero critique needs ~80% of the 2080-token model; the large savings (60-78%) are for other sections
   and other projects.

## Jengo Knowledge API facts (verified live, 2026-10-12)
* Auth: `Authorization: Bearer km_...`. Routes used: `GET /api/projects/{slug}/files/{id}` (metadata incl.
  `currentVersionId`), `GET .../files?search=<name>` (substring match on name, so filter for exact), `GET
  .../files/{id}/content` (raw bytes).
* `content?version=N` takes the version **number** (`FileVersions.VersionNumber`), while the metadata exposes the
  version **id** (`currentVersionId`, e.g. 591 for number 1). Pinning a download to the version just checked therefore
  needs an extra `/versions` call; the retrieval module does not pin.
* File 527 = project `a client project`, version id 591 (2026-10-03). No `design-dna-*` file exists as of 2026-10-12.

## Traps hit in this session
* **mtime-ordered eviction is not deterministic on Windows.** A file cache that evicts oldest-by-mtime lost the newest
  entry in ~1 of 5 test runs: quickly written files share an mtime, and a +1 ns step still collapses (NTFS keeps 100 ns).
  Fix: stamp each write with a strictly rising time, at least 1 ms apart, via `os.utime(ns=...)`; 0 failures in 40 runs.
* **urllib forwards the Authorization header across redirects.** Use an opener whose `redirect_request` returns None and
  treat 3xx as an error; the test uses two real local HTTP servers to prove the key never reaches the redirect target.
* **Shell-quoted heredocs eat backslashes** (again): a Python patch script turned `\b` in a regex into a backspace
  character and `\n` in test strings into real newlines (collection error). Edit source with the Edit/Write tools; see
  the existing memory note on quoted heredocs.
* Ambient `GH_TOKEN` is <ambient-account>; <ci-account> repos need the vault token, confirmed with `gh api user`,
  and git push needs the inline `http.extraheader` form (worktree remotes hold only the username).

## Open items
* Spec for 527 is a judgment call (hero navigation = `a client project/home/hero`, chat = `*/contact`); the owner to confirm.
* Django wiring is task 4827; feedback-to-Knowledge writing is task 4831 (should emit directives, keep `rule.id` stable).

## Connections
`bash-heredoc-double-backslash-collapse-invalid-json-1588.md` (the same backslash trap from the JSON side); the memory
note `jengoknowledge-product-store-doc-rest-upload-vault-4806` (same REST API, upload side).
