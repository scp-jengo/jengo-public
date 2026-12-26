# Predecessor gate names a PR number, but that PR object stays open/conflicting forever while its content is already live

## Context
Task 397 (coachingplatform, "test koppelen aan pakket/training") declared a hard predecessor
in its own description: "PR #9 (`feat/edino-demo-tenant`, tests-/groepenmodule) gemerged naar
main". Two prior sessions correctly diagnosed this as unmet and moved the task to
backlog/blocked, citing `gh pr view 9` showing `state: OPEN`, `mergeable: CONFLICTING`.

On the third pass, `gh pr view 9` still showed `OPEN`/`CONFLICTING` — same as before. But a
direct check of the actual model file the predecessor was gating
(`git show origin/main:backend/Coach.Api/Models/Toetsen.cs`) showed `Toets`/`ToetsAfname`/
`Groep`/`GroepToegang` already fully present on `main` (and `develop`, which contains `main`).
`git log origin/main --oneline --diff-filter=A -- backend/Coach.Api/Models/Toetsen.cs` traced it
to a single giant commit (`ded3716`, "feat(548): practical assessment + code editor +
three-grade certificate") whose commit body is a squashed history of ~25 features including
"feat: tests-module en groepen-module (personalitytest-integratie)" — i.e. the content of the
branch backing PR #9 was merged into `main` directly (a manual squash/merge outside the normal
PR flow, or PR #9's branch was merged via a different PR/commit entirely), while the PR #9
GitHub object itself was simply never closed and drifted into permanent merge-conflict against
a `main` that had since moved past it.

## The gap
Every existing predecessor-verification protocol (UPSTREAM-DEPENDENCY SHORT-CIRCUIT,
PROSE-DECLARED PREDECESSOR, PR-ALREADY-MERGED SHORT-CIRCUIT) checks predecessor status via
`gh pr view <N> --json state,mergedAt` and treats `OPEN` as "not yet satisfied, keep waiting /
blocking". That is normally correct — but it silently assumes a 1:1 relationship between "this
PR object's state" and "this PR's content is live", which a squash-merge-into-main-outside-the-PR
workflow (or any workflow where a PR gets superseded/duplicated by a separate merge) breaks. A
`gh pr view` state check alone cannot distinguish "predecessor genuinely unmet" from "predecessor
PR object is now a zombie — its content shipped through a different door".

## Fix / heuristic
When a task names a predecessor PR by number AND also names the concrete
file/model/table it's gating (as task 397's own technical notes did: "Toets/ToetsAfname/Groep/
GroepToegang bestaan alleen op de nog niet gemergede branch..."), verify the PREDECESSOR'S
CONTENT directly on the target base branch before trusting the PR object's live state:
  git show origin/<base>:<path/to/named/file.cs> | grep <NamedClass>
If the named symbols are already present, trace how with `git log <base> --oneline
--diff-filter=A -- <path>` and read that commit's full message — a large squash commit citing
the same feature name in its body confirms the content landed through an alternate path. Do NOT
keep re-blocking on the PR object's `OPEN`/`CONFLICTING` state once content-presence is confirmed
this way; that PR is very likely superseded and safe to ignore going forward (closing it is a
separate, optional cleanup — not blocking for the dependent task).

## Reuse
Any task whose Definition of Done cites "PR #N merged" as a hard gate should, on a
`gh pr view` OPEN result, fall back to a direct content check of whatever concrete
file/table/endpoint the task's own technical notes name as gated — before concluding the
predecessor is still unmet. This is cheap (one `git show`/`git log --diff-filter=A`) and avoids
an indefinite re-block loop on a task whose real blocker already resolved through a side door.

See also [[jengowork-migrated-task-comment-array-is-reverse-chronological]] for a related class
of "don't trust the obvious signal at face value" gap on this same task tracker.
