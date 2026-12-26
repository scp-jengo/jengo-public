---
title: A Python read-modify-write patch script on Windows turns an LF repo into CRLF (whole-file diff)
source: task 1046 (jengo-agi), 2026-09-30 - caught by `git diff --stat` showing 14k changed lines for a ~200-line change
type: pattern
date_integrated: 2026-09-30
tags: [windows, python, line-endings, git, patch-scripts, jengo-agi]
relevance_to_jengo: every headless session patches source with throwaway Python scripts; on this host that silently rewrites whole files
---

# Python text-mode patch scripts rewrite line endings on Windows

## Trigger
`open(p, encoding='utf-8').read()` then `open(p, 'w', encoding='utf-8').write(s)` on this Windows host. Reading in text
mode collapses `\r\n` to `\n`; writing in text mode expands every `\n` to `\r\n` (`os.linesep`). In a repo whose
committed content is LF (`core.autocrlf=false`, jengo-agi is such a repo: `git ls-files --eol` -> `i/lf`), the file comes
back **CRLF**. Nothing errors, the build passes, and `git diff --stat` shows the whole file replaced
(`Program.cs | 7651 +++---`, `AgentCoordinator.cs | 19031 ++++---`) for a 10-line change.

## Cause
Text-mode newline translation, not the editor: the file was LF before *and* after the read, so a round trip that looks
lossless is not. Files created with the `Write`/`Edit` tools stay LF; only the Python round trip flips them.

## Resolution
* `open(p, encoding='utf-8', newline='')` for BOTH the read and the write - bytes pass through untouched.
* Or use the `Edit` tool for anything that is a single unique replacement.
* Check line endings with `git ls-files --eol <paths>` (`i/lf w/crlf` = you flipped it). Do NOT trust
  `git show HEAD:f | grep -c $'\r$'` under Git Bash - it reported 100% CRLF for an LF blob and cost a wrong diagnosis.
* Always run `git diff --stat` after a scripted patch; a deletion count near the file length is the tell.
* Repair: `sed -i 's/\r$//' <files>` (then `git diff --stat` must be back to the real size).

## Related
* `committed-dist-crlf-only-diff-noise-before-staging.md`, `jengo-web-committed-dist-autocrlf-noise-vs-real-diff.md` -
  the opposite direction (repos with `autocrlf=true`, CRLF working copies).
* Companion trap seen in the same session: a Bash heredoc that carries a Python script with an odd number of `'`
  characters swallows the rest of the command; write the script with the `Write` tool and run the file
  (`bash-tool-heredoc-odd-single-quote-count-unexpected-eof`, auto-memory).

## Update 2026-10-14 (task 5460, taskmanager PR #366): a REVIEW round merged it - the stat is the tell, check it before `gh pr merge`

- A reviewer fixed one thing on the PR branch and merged. The merged commit's own `--stat` read
  `TaskDetailPanel.test.tsx | 3584 +++---` for a change that was really +84 lines; the file had flipped LF -> CRLF (the
  blob had 1834 CRLF and 0 LF, every other source file in the repo is LF). The review comment said "6 new panel tests" and
  never mentioned the size.
- Cost on develop: five open PRs that edit the same file (#367, #365, #350, #347, #166) would conflict wholesale, and the
  next `git blame` on the file is useless. Fixed in a follow-up PR (#370, pure line-ending restore, mergeable CLEAN in
  seconds because nobody had touched the file in between - fix these FAST).
- Pre-merge check (10 seconds): `gh pr view <N> --json additions,deletions` against what the PR claims. If a ~100-line
  feature shows thousands, run `git diff <base>...HEAD --ignore-space-at-eol --stat`; a large drop between the two means
  line-ending churn. Restore with a BINARY rewrite (`b.replace(b'
', b'
')`, read and write `'rb'`/`'wb'`), then
  confirm `git diff <pre-PR-commit> --stat -- <file>` is a pure addition.
- Counting CRs: `grep -c $'
'` is a false negative in this Bash tool (see [[taskmanager-resumed-wip-grep-cr-false-negative]]);
  count in Python on the blob bytes (`git show <rev>:<path> | python -c "import sys; b=sys.stdin.buffer.read(); print(b.count(b'
'))"`).
- Which tool wrote the CRLF is unknown (an editor tool on Windows is the likely source, not a Python script this time) - the
  rule is the same: never trust the diffstat of an edited file without looking at it.
