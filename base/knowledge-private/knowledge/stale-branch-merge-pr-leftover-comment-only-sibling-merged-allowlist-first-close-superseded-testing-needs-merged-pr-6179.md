# Stale-branch merge PR #315 (jengo-agi, task 6179): closed as superseded, testing gate needs a merged PR (2026-10-20)

Sibling of the 6162/6163/6166/6169 stale-branch notes. Same family ("Merged stale branch: <branch>" tasks), different ending.

## What the PR claimed vs what its diff was
- Title/merge notes: "redact clone URLs in logs + use vault credentials for repo checkout" (a security fix).
- Net diff against develop: 9 added lines = a 4-line explanatory comment in `RepoCheckoutService.BuildCloneUrl` plus three
  `.secretscan-ignore` entries. Read `gh pr diff` before the title; the title described the ORIGINAL stale commit, not the merge.
- The claimed features were already on develop: `SecretRedactor.Redact` on git stderr in `RunGitAsync`, and the
  `GitHub:TokensByOwner:<github-org>` VaultConfiguration mapping (see vault).
- The merge notes overclaimed: the original commit removed the GH_TOKEN/GITHUB_TOKEN env fallbacks; develop keeps them on
  purpose (loud warning, measured decision 2026-09-10). The PR did not change that, so "vault instead of ambient env" is only
  partly true. Flag it as an uncertainty instead of repeating it.

## The race that decided it
While this PR was in review, the 6163 session merged the SAME three allowlist entries to develop (PR #299). `gh pr merge`
then failed with `GraphQL: Pull Request has merge conflicts` although `mergeable` read MERGEABLE a few minutes earlier
(compare had said behind_by 0). After a multi-minute build/test, re-run `gh api repos/.../compare/develop...<head>`
(ahead/behind) BEFORE the merge call, and when it flips to diverged, diff the two files against the new develop: only comment
wording differed, nothing left worth a conflict-resolution round plus a self-deploy cycle (SelfDeployService redeploys on any
develop movement, drain-aware, 6h throttle) for a code comment.

## Verification that was cheap and real
- Import the pre-commit hook as a module (`importlib`, `pre-commit-secret-scan.py`) and call `scan_content(path, text)` +
  `load_allowlist()/is_allowlisted()` on the three fixtures: findings without the allowlist (fake ghp_ token, fake URL password),
  allowlisted with it. Proves the entries are needed AND that the fixtures hold only synthetic tokens.
- Clean `--no-incremental` build of the test project (0 errors) and 144/144 tests in the RepoCheckout / SecretRedactor /
  ManagementConsole / TestPipelineService / TestSuiteRunner groups.

## Gate behaviour after closing the PR (board 1, review lane)
- `PUT status=testing` -> 200 with `{"gate":"completion_evidence","missing":["merged_pr"]}`: testing needs a MERGED PR whose
  title/branch/body carries the task id, or an attached evidence file for a no-code task. First attempt showed
  `evidence_unverifiable` ("GitHub could not be reached") - transient; retry once, then the real reason appears. A
  closed-superseded PR can therefore never reach testing; do not merge a no-value change just to satisfy the gate.
- `review -> needs input` is 403 (transition not allowed); `feedback` is the fallback.
- `feedback` is gated by `input_summary` just like needs input: the newest comment must start with
  `**What I need from you:**` AND the sentence must be <= 120 chars. My first ask (~140 chars) led with the literal and was still
  refused (422 gate input_summary). Count the characters (`python -c "print(len(s))"`) before posting; the failed attempt cost
  one extra comment on the task.
- `review_confidence` is stored even when the status part of the same PUT is refused (read it back: 80 stayed).

## Reuse
For a "Merged stale branch" review: (1) diff first, title later; (2) grep develop for each claimed feature; (3) re-check
ahead/behind right before merging; (4) if only a comment is left, close superseded + feedback with a <=120-char ask rather than
forcing a merge; (5) auth: when all `gh` logins are invalid, see the 6172 memory note for the fallback.
