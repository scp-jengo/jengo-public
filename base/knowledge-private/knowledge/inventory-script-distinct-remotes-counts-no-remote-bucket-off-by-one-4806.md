# Inventory script: "distinct remotes" counted the no-remote bucket as a remote (off by one), 4806

Found while reviewing task 4806 (repo-consolidation research) on 2026-10-05, in the filing round that created follow-up tasks 4979-4989.

## What was wrong
`research/repo-inventory-4806.py` builds `rem = defaultdict(list)` keyed by remote and falls back to the key `"(no remote)"` for clones without one. It then prints `len(rem)` as "distinct remotes". With 3 clones that have no remote, that adds one phantom remote:
- printed: 87 base clones = 64 distinct remotes
- real: 63 distinct remotes + 3 clones without a remote
- the per-owner counts printed on the next line (35 + 21 + 4 + 1 + 1 + 1) already sum to 63, so the script contradicts itself.

The wrong 64 went into the analysis document, two earlier review approvals, task 4979's "how to test" baseline and the footnote of tasks 4980-4989.

## Pattern
A headline count computed as `len(dict)` is only right if every key is a real member. A fallback or sentinel key ("(no remote)", "unknown", "None") is a bucket, not a member. A review caught it only by adding up the per-owner parts and comparing with the headline.

## Check to apply
When a report prints a total next to a breakdown, add up the breakdown. If they differ by the size of a sentinel bucket, the total counts the bucket. Report the bucket separately (here: "3 clones without a remote").

## Handling used
The correction went on task 4979 (which rewrites the script and owns the baseline) as a comment; the 9 other descriptions were not edited because 4979-4982 were being refined concurrently and the footnote is not load-bearing. 4980's validator must expect 63.

Related: a client-repo-migration-4982-refined-org-has-3-repos-inventory-undercounts (the same inventory also undercounts per-org repos), jengo-repo-consolidation-analysis-4806-virtual-super-repo-recommendation.
