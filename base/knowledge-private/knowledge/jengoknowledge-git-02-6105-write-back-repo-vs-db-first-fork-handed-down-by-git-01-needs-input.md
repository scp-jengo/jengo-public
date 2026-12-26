# GIT-02 write-back (task 6105): the repo-first vs database-first fork was handed to this ticket, and the siblings disagree

Refined 2026-10-20 (JengoWork board 75 JengoKnowledge, task 6105). Final state: `needs input`, V13 / E21 / U5 / R55 / IC55.
The spec is on the task; this note is the next refiner's and implementer's inventory. Series baseline (what the
codebase already has): [[jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git]].

## Core claim

The GIT tickets contradict each other on one question and the contradiction lands on GIT-02: for a project linked to
an external repo, which side is the source of truth?

| Source | What it implies |
|---|---|
| Existing platform (`docs/git-interface.md`) | database first; git is a materialized view rebuilt by `GitMirrorService` |
| GIT-01 (6104, refined) | declares the write methods only (shape "frozen for GIT-02"), implements reads; says repo-first vs database-first "is decided in GIT-02/GIT-07" |
| GIT-02 ticket text | `save_file` lives on the provider; audit trail "via git log"; conflicts reported not overwritten: reads repo-first |
| GIT-07 ticket text | re-chunk "after every commit (via write-back or external push)": the index is derived from the repo, repo-first |
| GIT-03 (6106, refined) | the editor saves a normal DB version and GIT-02 "should hook the server-side version write": database-first |

Put to the owner as a one-letter question on the task (comment 30699): **A** database first (versioned save, then a hook
pushes to the repo; needs a per-document "not yet in repo / diverged" state because the version exists even when the
push is refused) or **B** repo first (recommended: a linked project's save goes pull, merge, commit, push and writes no
DB version; a conflict refuses the whole save and nothing is written anywhere; GIT-07 refreshes the index). Under B
the save endpoint branches on "is this project linked", so the editor needs no change either way.

## What GIT-02 has to build, not just orchestrate

- GIT-01 implements reads only. GIT-02 implements commit + push in BOTH the GitHub provider (REST through
  `PublicHttpGuard`) and the local provider (subprocess git like `GitMirrorService`). My first spec said GIT-01 owns
  raw clone/pull/commit/push; that was wrong and cost a correction (effort 13 -> 21).
- Do NOT reuse `GitController` / `GitMirrorService` / `GitPushIngestService`: they serve a Space AS a git remote, the
  opposite direction of a linked-repo client.
- Conflicts: `TextMerge.Merge(base, ours, theirs)` with base = the file at the commit the user opened; reuse the 409
  shapes `version_conflict` / `merge_conflict` from `docs/versioning.md`. Never force push; serialize saves per project.
- `ProvenancePolicy`: a default text never satisfies "Require commit message", so an AI-written message must stay a
  suggestion the user confirms on such projects.
- AI message: reuse `OpenAI:ApiKey` / `OpenAI:BaseUrl` (the `BaseUrl` override is the test seam the mock-LLM e2e and
  `BrandBlocksTests` already use). Fallback "Update <path>" so an LLM outage never blocks a save.
- Author = person's display name + the pseudonymous address (`user-<id>@knowledge.invalid`), as in versioning.md.
- Tokens by credential name through `ICredentialResolver`; local writes confined to GIT-01's allowed root.

## Process lesson (second occurrence, so it went into the skill)

I drafted from the siblings' BACKLOG text and from a local knowledge clone that is 1981 commits behind origin, so I
never saw the series note a sibling had already pushed. The refined GIT-01 and GIT-03 specs, which appeared while I
worked, contradicted two sentences I had written. GIT-04 (6108) logged the identical miss the same day. Fix now in
`skills/clickup-refinement.md` (sibling-overlap check, commit ee8a480): fetch origin and look up the series note via
`git ls-tree origin/main`, GET every sibling's CURRENT description and comments, and repeat both right before the
final PUT. A decision a sibling hands to your ticket is yours to resolve or escalate, never to assume.

## When the answer arrives

- **B**: drop "Assumes repo-first" from the description, keep the Done-when list, move to `refined`; comment on the
  editor ticket that its hook note is moot. **A**: rewrite the conflict and audit bullets around a sync state and a
  retry/resolve flow, raise risk, re-score.
- Either way the hard predecessor is GIT-01; the question does not need to be answered before GIT-01 lands.
