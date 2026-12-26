---
title: PowerShell quoting/escaping footguns found across a batch of auto-generated tools
source: JengoWork task 782 (jengo-system-private/tools, follow-up to task 757)
type: pattern
date_integrated: 2026-08-26
tags: [powershell, parsing, mojibake, encoding, quoting, tooling]
relevance_to_jengo: jengo-system-private/tools/*.ps1 was bulk-generated (or bulk-modified by an
  AUTO-USAGE TRACKING injector script) and shares a small set of recurring PowerShell syntax
  footguns. Recognizing these on sight turns a 30-file "each needs individual review" task into
  a handful of mechanical, root-cause-matched fixes instead of case-by-case archaeology.
---

# PowerShell quoting/escaping footguns found across a batch of auto-generated tools

## Core Claims

1. PowerShell single-quoted strings do NOT support backslash as an escape character at all —
   the only way to embed a literal `'` is to double it (`''`). A backslash before a quote is
   just a literal backslash; the following (undoubled) `'` still terminates the string.
2. Inside a double-quoted string or here-string, `$Name:` (a variable immediately followed by a
   colon) is parsed as an attempted scope/drive-qualifier reference (`$env:`, `$global:`, a PSDrive
   name), not as "the variable's value, then a literal colon" — regardless of what follows the
   colon. Fix: wrap as `${Name}:`.
2b. This same drive-qualifier ambiguity, and the single-quote-escaping rule above, both apply
   equally inside `$(...)`/here-strings, not just plain double-quoted strings — a subexpression's
   contents are parsed as real script code, so `$lcpDiff:F2` inside `$(...)` hits the identical
   trap as a bare `"$Name:"`.
3. A double-quoted string/here-string containing `` `u `` (backtick immediately followed by the
   letter u — e.g. markdown inline-code text like `` `useExamples` ``) is parsed as the start of a
   PowerShell 7 Unicode escape sequence (`` `u{XXXX} ``) and throws if no `{hex}` follows. Fix:
   double the backtick (`` ``useExamples` ``) to produce a literal backtick instead of triggering
   the escape.
4. A garbled/mojibake emoji byte sequence in a UTF-8 file is very often reversible: if each byte
   of the ORIGINAL correct UTF-8 emoji encoding got individually reinterpreted as a Windows-1252
   codepoint and then re-encoded to UTF-8 (a classic "opened as Latin-1, saved as UTF-8" pipeline
   bug), you can recover the exact original bytes by reversing that transform. Concretely: 🔧
   (`F0 9F 94 A7`) becomes `C3 B0 C5 B8 E2 80 9D C2 A7`, and ✅ (`E2 9C 85`) becomes
   `C3 A2 C5 93 E2 80 A6` — confirmed byte-for-byte against still-working sibling files in the
   same repo that use the same emoji correctly. Cross-checking a corrupted file's mojibake bytes
   against a known-good sibling using the same banner text is the fastest way to confirm the
   intended original content rather than guessing/stripping the emoji.
5. A PowerShell variable assigned from a multi-line external-command output (e.g.
   `$content = git show ":$file"`) is a `System.Object[]` (one array element per line), not a
   single string — even though it looks and interpolates like a string in casual use.
   `.Length` returns the line COUNT, not the character count. Calling an instance method that
   only exists on `string` (e.g. `.Substring(...)`) on that array does not error "method not
   found" — PowerShell forwards the call to (at least) the first element, so a `.Substring(0, N)`
   call throws "Index and length must refer to a location within the string" whenever N exceeds
   that first line's length, even though the intended target (the whole file) is plenty long.
   Fix: `$content = (git show ":$file") -join "` + "`" + `n"` to force a single string before any
   string-only operation.

## Key Concepts

- **Batch-generated tool debt**: jengo-system-private/tools/*.ps1 contains many near-identical
  scaffolded tools (same param-block shape, same Write-Host banner convention) produced by a
  templating/generation pass. A bug in the template (a bad escape, a corrupted emoji byte) is not
  a one-off — it is stamped identically across every tool built from that template. Once one
  instance is diagnosed, grep the whole `tools/` directory for the same literal bad byte sequence
  or syntax shape; the fix is usually a mechanical batch operation across N files, not N separate
  investigations. Task 782's 10-file mojibake fix and 11-file `${Var}:` fix are both this pattern.
- **fix-broken-param-blocks.ps1's conservative refusal to write partial fixes**: this script
  (written for task 757) explicitly declines to write a file back if the file still fails to
  parse after removing the AUTO-USAGE TRACKING injection block — it reports it as "unrelated
  failure" and moves on rather than leaving a half-fixed file. That is *why* these 30 files
  existed as a distinct follow-up task rather than silently getting a partial, still-broken fix:
  the script correctly refused to guess at unrelated bugs it wasn't designed to fix. This is a
  reusable design pattern for any future "sweep and fix N files" tool: verify with a real parser
  after the mechanical fix, and refuse to write if errors remain, rather than silently emitting
  a still-broken file.

## Implications for Jengo

- When diagnosing "N files in tools/ fail to parse", always check the actual PowerShell parser
  error per file (`[scriptblock]::Create` + read `$_.Exception.Message`) before assuming one
  shared root cause — task 757's own 45-file sweep assumed uniformity and was wrong for 30 of
  them.
- When fixing a "backslash-escaped quote" or "unescaped colon after a variable" bug, check the
  WHOLE file for other occurrences of the same literal substring before declaring it fixed — both
  `pii-detector.ps1` and `detect-mode.ps1` had the same bug repeated on non-adjacent lines, and a
  single-instance fix followed by a naive re-parse would have surfaced the second occurrence as a
  fresh, confusing error on a later line.
- Any tool in this directory that captures external-command output into a variable it later
  treats as a single string (`Substring`, `-match` against the whole blob, line-number-by-offset
  math) should be treated as suspect for the same array-vs-string bug found in
  `pre-commit-hook.ps1`'s secret scanner — worth a grep sweep (`git show|git log|git diff` piped
  straight into a variable without `-join`) across `tools/*.ps1` as a follow-up if this class of
  bug matters enough to chase proactively.

## Connections to Existing Knowledge

- Builds directly on the prior task 757 fix (`jengo-system-private/tools/fix-broken-param-blocks.ps1`,
  commit `3dadb62`), which fixed the AUTO-USAGE TRACKING bare-parameter injection shape and
  correctly identified — without fixing — these 30 files as having unrelated root causes.
- Sibling gotcha already known to this system: MSYS-path vs Windows-path divergence for
  Python/`.NET` (`jengo-knowledge-private/knowledge/write-tool-tmp-vs-bash-tmp-divergence.md`) is
  a different flavor of the same general lesson — "the shell/language boundary silently changes
  what a value actually is," here manifesting as multi-line command output silently becoming an
  array instead of a string.

## Actionable Takeaways

- When writing or reviewing new PowerShell tooling in this repo, treat `\` before a quote inside
  a single-quoted string, `$Name:` inside any double-quoted context, and `` `u `` inside any
  double-quoted context as immediate red flags — all three are silent-until-parsed footguns with
  no benign use case in this codebase.
- When capturing multi-line external command output into a PowerShell variable for later string
  operations, always `-join "` + "`" + `n"` (or use `Out-String`) rather than assuming the raw
  assignment is already a single string.
