---
title: Lango SSH parser redirection/heredoc gap — chose deny-as-ambiguous, not decide-as-action
source: JengoWork task 3139 (Lango board 64), PR <github-org>/lango#21
type: pattern
date_integrated: 2026-09-16
tags: [lango, security-parser, adr, fail-closed, code-review-heuristic]
relevance_to_jengo: a reusable heuristic for "does this unmodelled construct become a new
  decidable action, or does it just deny the line" whenever a future task touches a
  security-relevant parser fed by an allowlist policy.
---

# Lango SSH parser redirection/heredoc gap — deny-as-ambiguous over decide-as-action

## Core Claims

1. `SshCommandLine.cs` decomposed shell lines and denied ambiguous constructs (`$(...)`,
   backtick substitution, unterminated quotes) per ADR 0018, but had one place that failed
   *open*: redirection operators (`>`, `>>`, `2>`, `&>`, `<`) and here-docs/here-strings
   (`<<`, `<<-`, `<<<`) were swallowed into the preceding command's argument list, so
   `cat /etc/shadow > /tmp/x` matched an endpoint pattern of `cat *` and was silently allowed.
2. Two designs would both satisfy "no input path leaves an unmodelled operator resulting in
   Allow": (a) decide the redirect target as its own action through the same
   default-deny policy engine, or (b) deny the whole line as ambiguous, the same mechanism
   already used for substitution.
3. Chose (b). The deciding factor was not "which one is safer" (default-deny protects both)
   but "which one risks a NEW, subtler bypass": extracting a trustworthy target path from a
   redirect requires the same word-splitting/quoting completeness the parser deliberately
   does not claim elsewhere (ADR 0018's own stated design philosophy), and a wrong extraction
   — naming a narrower target than what the shell would really write to — is a bypass with
   the fix's own fingerprints on it. A here-document has no path to extract at all; its body
   spans subsequent lines to a terminator, which is exactly the shell-grammar completeness
   ADR 0018 already declined to take on for substitution.
4. A record is never edited to change a decision (per this repo's own ADR README convention)
   — but a factual correction to an already-flagged, still-open gap is not a decision reversal.
   Handled it as: new ADR (0031) making the actual decision + full argument, plus a minimal
   factual edit to the OLD record's Consequences paragraph pointing at the new one, instead of
   leaving stale text that implies the gap is still open.

## Key Concepts

- **Fail-closed heuristic for security parsers:** when a construct is genuinely decidable
  (a clean, unambiguous target exists) AND the surrounding policy engine is real default-deny,
  deciding it as its own action is *available* — but "available" isn't sufficient. Ask whether
  correctly resolving that decidable value needs the same completeness the parser already
  declined elsewhere. If yes, unify with the existing ambiguous-deny mechanism instead of
  building new decision-plumbing whose main defect is `default deny` is now protecting a
  false sense of precision.
- **ADR amendment convention:** supersede via a new numbered record; correct only outright
  factual staleness in the old one (a pointer, not a rewrite of its argument).

## Implications for Jengo

When reviewing or implementing a task that says "either decide this as an action, or deny it
as ambiguous — argue whichever you pick," the reflex should not be "decide is more precise, so
prefer it." Precision that depends on getting parsing exactly right, inside a component whose
own founding ADR already says it is deliberately conservative rather than a complete grammar,
is itself a new attack surface. Prefer extending the existing fail-closed mechanism unless the
decidable value is trivially unambiguous under every quoting/escaping case already covered by
tests.

## Connections to Existing Knowledge

- ADR 0018 (`docs/adr/0018-...md` in the lango repo) is the founding precedent for "unmodelled
  construct sets IsAmbiguous, not partial-parse-and-decide."
- General pattern also relevant to `[[jengo-lango-adr-argued-design-choice-pattern]]` if a
  future Lango task encounters a similar fork (not yet written — mark for later).

## Actionable Takeaways

- On any future Lango parser task with a "decide vs. deny" fork: check whether the decidable
  value's extraction depends on shell-grammar completeness the codebase has already declined
  elsewhere before reaching for the more "precise" decide-as-action option.
- When correcting an ADR that documented an open gap now closed by a new ADR, edit only the
  specific stale paragraph to point at the new record — do not rewrite the old ADR's argument.
