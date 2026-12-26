# Fourth occurrence: `git pull --rebase --autostash` in the shared jengo-knowledge-private clone (task 5820, 2026-10-18)

Base incident and rule: [[git-pull-rebase-autostash-in-diverged-shared-knowledge-clone-stashes-others-wip-5127]]
(first seen in task 2944, again in 5127). This note only records what the fourth run added.

## Why it keeps happening
The standing wrap-up text tells every session to `cd jengo-knowledge-private && git add ... && git commit && git push`.
That clone is badly diverged (562 local vs 1535 remote commits), so a plain push is rejected and the next reflex is
`git pull --rebase --autostash`. The auto-memory note about this clone was in the session index but was not opened
before the command was run. A one-line index title does not stop a reflex; the instruction that produces the reflex
has to change (use a sparse scratch clone in the wrap-up text itself). That prompt lives in jengo-agi
`AgentCoordinator.cs`; changing it needs a build and a deploy, so it is left as a recommendation for the owner.

## New details observed
- The 120 s tool timeout backgrounded the pull; it kept running 2.5 min. `Get-CimInstance Win32_Process` showed the
  pull (PID parent = my tool shell) and its child `git rebase -q --autostash --onto X X`; `taskkill /F /T /PID <pull pid>`
  killed exactly those two and nothing else (other sessions' git processes were running at the same moment).
- `--autostash` reset the working tree only AFTER my first `git status` (7 modified files were still visible at 21:25,
  gone by 21:28). A status check shortly after the start can therefore look harmless.
- After the kill, `.git/rebase-merge/` contained only the file `autostash`; `git status` still printed
  "On branch main" with no rebase banner, and `git rebase --abort` failed with
  `could not read '.git/rebase-merge/head-name'` without re-applying anything.

## Recovery (no data lost)
`AS=$(cat .git/rebase-merge/autostash)` -> `git cat-file -t $AS` is `commit` -> `git update-ref refs/jengo-backup/x $AS`
-> `rm -r .git/rebase-merge` (only the stub) -> `git stash apply $AS` -> `git diff --stat $AS -- .` empty ->
`git update-ref -d refs/jengo-backup/x`. Untracked files are never in an autostash.

## Publishing without touching the shared clone
`git clone --depth 1 --no-checkout user@example.com<github-org>:<github-org>/jengo-knowledge-private.git kp`, then
`MSYS_NO_PATHCONV=1 git sparse-checkout set --no-cone '/events/' '/insights/insights.jsonl' '/logs/reflection.log.md' '/logs/session-counter.txt'`
(without `MSYS_NO_PATHCONV` Git Bash turns the leading `/` into `C:/Program Files/Git/...` and nothing is checked out),
`git read-tree -mu HEAD`, `git fetch && git reset --hard origin/main` right before appending, `git add --sparse <knowledge doc>`
(new files outside the sparse set need `--sparse`), commit, push. Check an append-only jsonl diff shows no `-` lines.

Related: [[jengoknowledge-5820-genui-01-review-pr67-merged-sse-fetch-override-playwright-harness-stacked-pr68-kept-branch-markdown-link-injection-5839]]
