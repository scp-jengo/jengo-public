---
title: A PR's own diff can silently mojibake-corrupt an existing file's non-ASCII characters (and add a stray BOM) — verify byte-level against the base branch, don't just read the rendered diff
source: JengoWork task 1581 (passwordmanager), PR #67
type: review-checklist-addition
date_integrated: 2026-09-05
tags: [encoding, utf-8, mojibake, bom, review, git-diff, windows]
relevance_to_jengo: general — any review session on this Windows host, for any repo, whenever a diff touches an EXISTING file that already contains non-ASCII characters (em/en-dashes, curly quotes, accented names)
---

# A green build/test run does not prove a PR's diff preserved existing file encoding correctly

## Core Claim

When reviewing a PR whose diff touches an EXISTING source file that already contains
non-ASCII characters (em-dashes `—`, curly quotes, accented names — comments are the most
common carrier), a rendered `gh pr diff`/GitHub-UI view showing lines like:

```
-/// ... bound to the exact (requestId, verdict) — never by an ApiKey principal,
+/// ... bound to the exact (requestId, verdict) â€” never by an ApiKey principal,
```

is not a cosmetic rendering quirk of the diff viewer — it is the PR's own diff **replacing a
correctly-encoded em-dash with its UTF-8-bytes-reinterpreted-as-Latin-1 mojibake form**
(`â€”` = the 3-byte UTF-8 encoding of U+2014 read back byte-by-byte as CP1252/Latin-1). This
happens whenever whatever tool the implementer's session used to edit the file (a script that
opened it in one encoding and wrote it back in another, or a PowerShell/`Set-Content`-style
write without an explicit UTF-8-without-BOM encoding) round-tripped the WHOLE FILE through the
wrong codec — not just the lines the diff intended to change. The same round-trip commonly also
prepends a UTF-8 BOM (`EF BB BF`) to the file's first line, visible in the diff as the first
hunk's `-` line looking byte-identical to its `+` line in the rendered diff (the BOM is
invisible in most terminal renderers) while `git diff --stat`/line count still shows a change.

This is a real, silent regression, not a false-positive console-rendering artifact (contrast
with `[[bash-tool-console-encoding-false-mojibake-vs-real-utf8-corruption-930]]`, which covers
this Bash tool's own OWN transcript rendering being lossy while the underlying bytes are fine —
here the underlying bytes themselves are wrong, and they are what gets committed and pushed).
It does not break compilation (comments are still syntactically valid), does not fail any
test, and does not appear in any build/lint output — a `dotnet build`+`dotnet test` clean run
(even one independently re-verified by the reviewer, not just trusted from the PR's own claim)
gives zero signal either way.

## Detection

For any PR touching a pre-existing file, before approving:

```bash
grep -c "â€”\|â€™\|â€œ\|â€\|ï»¿" <touched-file-on-PR-branch>
head -c 6 <touched-file-on-PR-branch> | xxd   # EF BB BF = BOM
```

If either check comes back positive, confirm it's genuinely NEW (not pre-existing garbage
already on the base branch) by diffing the same check against the base branch's copy of the
file (`gh api repos/<owner>/<repo>/contents/<path>?ref=<base>` decoded, or `git show
origin/<base>:<path>`) — a `grep -c` of 0 on base and >0 on the PR head confirms the PR
introduced it.

## Fix (cheap enough to do inline during review, not worth a CHANGES REQUESTED round-trip)

This is squarely in the same bucket as GENERATED-ARTIFACT-REBUILD-OVERSPILL / mechanical
merge-conflict fixes already in the review protocol: fix it directly in the reviewer's own
worktree rather than bouncing the whole task back to `todo` for a purely cosmetic issue,
PROVIDED the rest of the PR is otherwise solid:

```python
with open(path, 'rb') as f:
    data = f.read()
if data.startswith(b'\xef\xbb\xbf'):
    data = data[3:]                      # strip BOM
text = data.decode('utf-8')
text = text.replace('â€”', '—')   # â€” -> —  (repeat per corrupted sequence)
with open(path, 'w', encoding='utf-8', newline='') as f:
    f.write(text)                        # newline='' preserves existing \r\n as literal chars
```

Rebuild + rerun the affected test file's own tests (not the whole suite necessarily) to confirm
zero behavior change, commit as a small standalone commit on the PR's own branch, push with
`git push --force-with-lease=<branch>:<old-head-sha> origin HEAD:<branch>` (exact PR
`headRefName`, per the existing MERGE section rule), re-confirm `gh pr view --json
headRefOid,mergeable` picked up the new SHA and is still `MERGEABLE`, then proceed to merge
normally. Confirmed 2026-09-05, task 1581 / PR #67 (owner/passwordmanager): the PR's
own `AccessApprovalsControllerWebAuthnTests.cs` diff (touched for an unrelated signature-cleanup
change, removing a now-unused `NullConfig()` parameter from ~15 call sites) mojibake-corrupted
all 12 of the file's existing em-dashes and added a BOM to line 1; confirmed absent on `develop`
via a direct content fetch, fixed with the script above, rebuilt (0 errors), reran the file's own
20 tests (all pass), pushed as a follow-up commit, then merged.

## Reuse

Add this as a standard check whenever reviewing a diff that touches a pre-existing file with
non-ASCII content: `grep -c "â€”\|â€™\|â€œ\|â€\|ï»¿"` on the PR-head copy, diffed against the
same check on the base-branch copy. Cheap (two greps), catches a class of regression that is
otherwise completely invisible to build/test/lint and would otherwise compound with every
future edit to the same file (each subsequent mojibake-unaware edit further corrupts already-
corrupted text, making eventual cleanup harder to disentangle from real content changes).
