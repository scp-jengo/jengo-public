---
title: A derived column in a generated manifest is an acceptance item - check it against ground truth (STM provenance 5182)
source: task 5182 (simple-translation-manager), PR #44 review
type: pattern
date_integrated: 2026-10-09
tags: [code-review, generated-artifacts, manifest, wordpress-plugin, simple-translation-manager, ci]
relevance_to_jengo: PR #44 passed 216 tests and a careful self-review while its private manifest named the WRONG symbol for 21 of 30 docblock markers. Generated reports (manifests, release records, comparison reports) are deliverables with their own correctness; tests that assert structure ("a symbol field exists") do not cover them.
---

# A derived column in a generated manifest needs an independent ground-truth check

## What happened

Task 5182 asked for a private manifest with, per recognition point, "file/symbol, introduction commit and release". PR #44 delivered `bin/provenance.php manifest`. Tests pinned that the manifest builds, is written outside the repo and lists the markers. Nothing checked that the `symbol` column was right.

`stm_prov_symbol_for_line()` walks BACKWARDS from a tag to the nearest `function`/`const`. That is correct for a comment inside a function body, and wrong for a tag inside a docblock, because a docblock documents the declaration AFTER it. Result in the shipped candidate manifest: `[STM-SYM-02]` (the docblock of `Cache::VERSION_KEY`) was filed under `Cache::TTL`, `[STM-DN-04]` under `Cache::VERSION_KEY` instead of `get_translation`, and so on: 21 of 30 design-note/symbol-doc markers, all 6 symbol-doc ones. The code comment said "best effort" and the demo report printed the same wrong symbols, so it looked plausible.

## How it was caught (cheap, ~30 lines)

Do not read the generator, recompute the column independently from the source and diff:

1. Run the tool, load the JSON.
2. For each marker whose line sits inside a `/** ... */` block, find the end of the block and the first `function|const|class` after it; compare with the manifest's `symbol`.
3. Count mismatches. 21/21 docblock markers mismatched, 0 inline ones.

Fix (review session, commit 846a79a): `stm_prov_documented_symbol()` resolves a docblock tag to the declaration that follows; inline tags keep the enclosing-function rule. Two regression tests (synthetic class; every `symbol-doc` in the real tree resolves to a constant). Re-run of the check: 0 mismatches.

## Rule for reviewers

When a PR's deliverable is a generated artifact (manifest, release record, report), list every column the acceptance text names ("file/symbol, introduction commit, release") and verify each against an independent computation. A "best effort" comment on the heuristic is the tell. Tests that only check the artifact's shape will not catch it. The same applies to `introduced_in` (squash merge rewrites commit ids: the PR correctly says the authoritative manifest is generated from master at release) and to the ZIP hash.

## STM facts learned in the same review

- `git archive --format=zip` stamps entries with the COMMIT time: same tree, new commit = new ZIP SHA-256 (408146 bytes both times, different hash). A release record is bound to its commit; `verify-release` (rebuild from the recorded commit) proves it, and a squash merge always changes the hash. Cross-machine byte reproducibility also depends on the git/zlib version; the record does not state it.
- GitHub Actions is disabled on `owner/simple-translation-manager` on purpose (master commit e4cdf91 "Document why GitHub Actions is disabled"; `actions/permissions` enabled=false). So no CI ran on the PR: the reviewer has to run PHPUnit, php -l, phpcs (the repo's own vendor has no phpcs; a sibling worktree's `vendor/bin/phpcs` works) and the comment-only token proof locally. There is no pcov/xdebug on this host, so the 80% diff-coverage gate cannot be run either (see [[stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers]]; PR #44 changes ~50 error returns that only a static test covers).
- Trunk is `master` (default branch, release-tag.yml, every recent merge). `develop` exists but is stale (1 orphan Pods commit, 4 behind). Merged to master and flagged it; reconciling or deleting `develop` is the owner's call.
- JengoWork refuses `PUT status=testing` with `{"gate":"comment","missing":["comment"]}` until the task has a fresh agent comment: post the comment first, then PUT status with `review_confidence` in the same call.
- Cheap proofs worth reusing: token-stream diff (comments/whitespace stripped) between two refs lists exactly which files changed behaviour (69 of 87 files were comment-only); a normalised list of hook/route/option calls master vs branch (227 vs 227, identical) proves "public API unchanged".

## Links

Related: [[stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers]], [[stm-fakewpdb-cannot-parse-aliased-subquery-sql-render-template-directly]].
