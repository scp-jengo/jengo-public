---
title: A single embedded NUL byte in a new C# file makes git/GitHub render the whole file as binary, hiding it from PR review
task: JengoWork task 390 (Coaching Platform board), PR #16
date: 2026-08-22
---

## What happened

Reviewing PR #16 (<github-org>/coachingplatform, per-tenant kennisbank chunk-embeddings +
top-K retrieval), `gh pr diff 16` rendered one of the PR's two most important new files —
`KennisRetrievalService.cs`, a 140-line, brand-new core service — as:

```
diff --git a/backend/Coach.Api/Services/KennisRetrievalService.cs b/backend/Coach.Api/Services/KennisRetrievalService.cs
new file mode 100644
index 0000000..56729ee
Binary files /dev/null and b/backend/Coach.Api/Services/KennisRetrievalService.cs differ
```

`git diff --stat` agreed: `1 file changed, 0 insertions(+), 0 deletions(-)` for a file that
in fact had 140 real lines of new C# code. GitHub's own PR web UI shows the same thing to a
human reviewer — "This file has a binary content and can't be displayed" — for a file that is
plain UTF-8 text everywhere else.

## Root cause

The file's `Hash()` helper builds a hash-invalidation key by joining two strings:

```csharp
var bytes = Encoding.UTF8.GetBytes(doc.Titel + "\0" + doc.Inhoud);
```

Fetching the raw blob and inspecting it byte-for-byte (`gh api .../contents/...` +
`base64 -d`, then a `python -c` byte scan for `b==0`) found exactly **one** NUL byte (0x00)
in the whole 6371-byte file, sitting inside that string literal where a plain space (`" "`)
was evidently intended. C# allows an embedded NUL inside a string literal — it compiled and
ran without error or warning, and functionally a NUL separator is if anything a *better*
disambiguator between `Titel` and `Inhoud` than a space (avoids `"AB" + " " + "C"` vs
`"A" + " " + "BC"` collisions). But git's binary-file heuristic scans for a NUL byte
anywhere in the first several KB of a blob and, on finding one, treats the whole file as
binary for diffing purposes — regardless of context, and regardless of how the rest of the
file reads as ordinary source text.

The likely origin: an editor/tool substitution accident during authoring (a control
character typed or pasted in place of a space) — this is speculative, but the fix and the
lesson don't depend on pinning the exact cause.

## Why a normal review pass can miss this

- `gh pr diff` / `git diff` / GitHub's web diff all report the SAME "binary, not shown"
  result — there is no dedicated tool signal (no warning, no lint, no test failure) that
  flags this. The PR's own build (`dotnet build`) and test run (a live re-run of the RagBench
  benchmark) both pass cleanly, because the compiler and CLR don't care about embedded NULs
  in string literals.
- A reviewer who only reads `gh pr diff`'s *text* output for this file sees nothing at all —
  no hunk, no line count, nothing to prompt "let me go check this file another way." The
  absence is silent unless you notice the literal words "Binary files ... differ" for a file
  you know is source code, and stop to investigate why.
- Fetching the raw content via the GitHub Contents API bypasses git's diff machinery
  entirely and shows the real text — that's the only way this surfaced.

## Detection recipe

Whenever `gh pr diff`/`git diff` reports **"Binary files ... differ"** for a file whose
extension implies plain text (`.cs`, `.ts`, `.py`, `.md`, anything not genuinely binary):

1. Fetch the raw blob directly, bypassing diff tooling:
   `gh api repos/<owner>/<repo>/contents/<path>?ref=<sha> --jq '.content' | base64 -d`
2. Byte-scan it for NUL and other control characters (a one-line Python script is enough:
   `[i for i,b in enumerate(data) if b==0]`, and separately check `0 < b < 9 or 13 < b < 32`
   for other stray control bytes).
3. If exactly one (or a few) NUL/control bytes turn up inside what is otherwise normal
   source text, this is very likely an accidental keystroke, not a deliberate binary
   payload — read the surrounding ~40 bytes to see what character was probably intended.
4. Fix by replacing the byte with the evidently-intended character (here: NUL → space),
   rebuild, and re-run whatever test/benchmark exercises that code path to confirm no
   functional regression (changing a hash-separator character is safe by construction here,
   since it only ever affects a content-freshness cache key, not the hashed content itself).
5. Confirm the fix actually worked by diffing the FIXED content against `/dev/null` (what the
   real PR diff computes for a brand-new file), not by diffing your local edit against the
   OLD blob — `git diff` treats a diff as binary if **either side** contains a NUL, so
   diffing your fix against the still-NUL-containing committed blob will still show
   "Binary files differ" even though your new content is completely clean. Use
   `git diff --no-index /dev/null <path>` (or the equivalent contents-API refetch after
   pushing) to see the real, final PR diff.

## Why this is worth fixing, not just noting

This is not a logic bug and doesn't violate any stated acceptance criterion — the task's
own Done-when items are all otherwise satisfied. But it is a *reviewability* bug: it hides
the PR's single most important new file from every normal code-review surface (GitHub's PR
view, `git diff`, `git show`, `git log -p`) for as long as the NUL byte stays in the file —
not just for this PR, but for every future diff that touches this file, forever, until
someone notices and fixes it. Given how cheap the fix is (one byte, mechanically confirmed
safe), this review session fixed it directly rather than bouncing to CHANGES REQUESTED —
consistent with the existing precedent of applying trivial, unambiguous fixes in-session
when the risk of a functional regression is effectively zero and independently reverified.

## Generalized rule

Treat "Binary files ... differ" on a file whose path/extension says it's text as a signal
worth a 30-second detour, not just an artifact of a genuinely binary asset (image, font,
compiled blob) landing in the diff. The fix is cheap; the alternative is a PR's core new
code silently never getting human eyes on GitHub.

## Related

- [[coachingplatform-kennisbank-chunk-embeddings-390-pr16-review]] — the task/PR this was
  found on.
- The existing review protocol's "wrong git ref" gotcha (pushing a fix to a name you chose
  yourself instead of the PR's actual `headRefName` silently creates an unrelated branch)
  applies here too — hit and self-corrected in the same session: verify `gh pr view <N>
  --json headRefOid` actually changed after pushing a review-session fix, and delete any
  stray branch created by a wrong-ref push.
