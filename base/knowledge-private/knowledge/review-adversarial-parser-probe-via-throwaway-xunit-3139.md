---
title: Reviewing a security parser's "argue deny-vs-decide" fix — verify with a throwaway adversarial xUnit probe, not just reading the diff
source: JengoWork task 3139 (Lango board 64), PR <github-org>/lango#21, review session 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [code-review, security-parser, adversarial-testing, xunit, fail-closed, lango]
relevance_to_jengo: reusable review technique for any "argued adversarially: try to construct
  a bypass" acceptance criterion on a security-relevant parser/matcher — cheap, definitive,
  and catches both real bypasses and false alarms from the reviewer's own untested intuition.
---

# Reviewing a security parser's deny-vs-decide fix — verify with a throwaway adversarial xUnit probe

## Core Claims

1. A task's own "How to review" section can explicitly demand adversarial verification
   ("try to construct a line that still slips a write past a command-only Allow") — this is
   an instruction to actually attempt bypasses, not just read the diff and reason about
   whether it looks complete.
2. For a parser with a public static entry point (`SshCommandParser.Parse(string)` here), the
   cheapest way to satisfy that instruction is a throwaway `[Theory]`/`[InlineData]` xUnit
   probe added directly in the target project, covering operator variants and edge cases the
   shipped test file doesn't already assert: fd-duplication forms (`2>&1`), force-overwrite
   (`>|`), heredoc combined with a pipe, backslash-newline line continuation before an
   operator, and quote constructs the shipped tests didn't try (`$'...'`-style ANSI-C
   quoting). Run it, read the result, delete the file before finishing — it never enters the
   PR diff.
3. **A probe assertion can itself be wrong, and discovering that is still a valid review
   outcome — the diagnostic step is to trace what a REAL shell would do with the exact same
   input, not to assume the parser is buggy because a test failed.** In this session, a probe
   asserting `$'\x3e' ...` (intended: a raw `>` masquerading via ANSI-C-quote syntax) should
   be flagged ambiguous failed — reading the actual generated `.cs` file showed a shell-tool
   argument-passing quirk had turned the intended `\x3e` into a literal `>` character embedded
   inside a `$'...'` construct. Tracing what real bash does with `$'>'` (a quoted literal
   argument, not an unquoted redirect operator) showed the parser's "no redirect" verdict was
   CORRECT, not a bypass — `$` before `'` falls through this parser's default case as an
   ordinary character, and the following `'` enters existing single-quote tracking exactly
   the same way it would for a bare `'`, which happens to reproduce real bash's actual
   quoting semantics for this construct without the parser having any special-cased `$'...'`
   handling at all.
4. The general adversarial-probe checklist that generalizes beyond this one parser: verify
   every documented operator/keyword is matched (positive cases), every quoted/escaped form of
   the same character is NOT matched (negative cases, false-positive check), and specifically
   probe constructs the codebase's OWN existing quote-tracking machinery already handles for
   an unrelated reason (here: single-quote tracking, originally there for ordinary `'...'`
   arguments) — a new detection feature reusing existing machinery inherits both its
   correctness AND its blind spots for free, and testing the overlap is how you find out which.

## Key Concepts

- **Ambiguous-line short-circuit as the security boundary, not the internal command list.**
  In `SshSessionPep.DecideAsync`, `if (parsed.IsAmbiguous) return Denied` runs before
  `parsed.Commands` is ever consulted — meaning how the ambiguous branch chops the remainder
  of the line into (possibly nonsensical) `SshCommand` objects is cosmetically wrong at worst,
  never security-relevant, as long as `IsAmbiguous` itself is set correctly. This narrows what
  actually needs adversarial testing: only the boolean, not the downstream parse tree.
- **False-negative-in-the-probe vs. false-negative-in-the-parser.** A probe result that
  contradicts expectation has two possible root causes — the parser has a real bypass, or the
  probe's own expectation (or its actual runtime input, corrupted by tooling) was wrong. Both
  must be distinguished by tracing real-shell semantics for the EXACT bytes the probe actually
  ran, not the bytes the reviewer intended to write.

## Implications for Jengo

When a task's "How to review" section names adversarial verification explicitly, budget one
throwaway test file into the review pass — it is cheap (minutes), produces a definitive
pass/fail per case instead of a reviewer's unverified intuition, and its false alarms (as in
claim 3) are themselves useful: they force tracing the exact semantics being defended, which
is exactly the kind of verification a "looks complete" diff read skips.

## Connections to Existing Knowledge

- `[[lango-3139-redirect-heredoc-deny-ambiguous-not-decide-as-action]]` — the implementation
  session's own knowledge doc, covering the "which of the two options to pick" decision this
  review session verified rather than re-litigated.
- General pattern: this is a security-parser-specific instance of "verify a claim, don't
  inherit it" — same spirit as the many headless-verification patterns cataloged in
  `jengo-system-private/CLAUDE.md`'s Agentic Debugger section, applied here to a fail-closed
  boolean rather than a UI/API contract.

## Actionable Takeaways

- On any future review of a "recognizes construct X, denies as ambiguous" parser fix: write
  the adversarial probe as real code against the real entry point, not as a mental walkthrough
  of the diff. Include fd-duplication/force-overwrite/line-continuation/ANSI-C-quote variants
  even when the shipped tests don't mention them — they're cheap to add and are exactly where
  quoting-adjacent bugs hide.
- When a probe "fails" (assertion doesn't match expectation), read the generated test source
  literally before concluding the target code is buggy — string-literal escaping in whatever
  tool authored the probe (C# `\x` hex escapes, shell heredoc quoting, JSON string decoding)
  can silently change what was actually asserted.
