---
title: Coach OS 5827 round 2 - a tag sanitizer must fail closed on tags it cannot parse (stray quote), the suggested fallback still had a hole, and a spec-tokenizer fuzz test finds what hand-picked rows miss
source: JengoWork task 5827 (board 8, 2026-10-18), TODO dispatch after the second CHANGES REQUESTED on <github-org>/coachingplatform PR #118 (commit 564d833)
type: discovery
date_integrated: 2026-10-18
tags: [coachos, coachingplatform, sanitizer, xss, redos, regex, fuzz, testing, board-8]
relevance_to_jengo: any regex-based HTML sanitizer written or reviewed here can fail open on malformed tags and go cubic on truncated ones; this is the checklist and test pattern that closed both
---

# Coach OS 5827 round 2: sanitizer fails open and goes cubic

Follows [[coachos-5827-fix-round-gloss-recall-needs-three-detectors-tag-aware-sanitizer-pr-link-clears-evidence-gate]]. Round 1 made `SaneerHtml` tag-aware (strip `on*=` only inside real start tags, so escaped sample code keeps `onclick`). The review of that rewrite found two regressions the old global regex did not have.

## Core Claims

1. **"Cannot parse" must route to a blunt strip, never to pass-through.** A quote-aware start-tag regex (`"..."|'...'|[^>"']`) finds NO tag when there is one stray quote: `<img src=x" onerror=alert(1)>` matched nothing and the whole tag was left alone, while a browser splits attributes on whitespace and runs the handler. Fix: a second alternation branch `(?<kapot><[a-zA-Z][^>]*>?)` that takes every `<letter...` the first branch cannot parse and strips `on\w+=` (and `javascript:` urls) from it.
2. **The reviewer's suggested fallback still had a hole.** It used `[^<>]*`, which stops at the next `<`. `<img src=x" <1 onclick=alert(1)>` has a `<1` that does not start a tag (a letter is required) but a browser keeps it as an attribute name, so the onclick ran. The fallback has to run to the next `>` (or the end), not to the next `<`. Lesson: when a review hands you a checked fix, re-derive the HTML tokenizer states for the edge it touches before copying it.
3. **Property-test the sanitizer against an independent reference tokenizer.** ~60 lines implementing the spec's tag-open, attribute-name and attribute-value states (first char of a name is always part of it, even `=`/`"`; unquoted values end at whitespace or `>`; EOF in a tag drops the tag). Test = seeded `Random(5827)`, 30 000 strings glued from 23 fragments (`<`, `>`, `"`, `'`, `=`, `/`, ` onerror=`, `<img `, `javascript:` ...), assert the sanitized output has zero attribute names matching `^on[a-z]+$`. Runs in about 0.2 s. Add a guard test that the tokenizer DOES see the known attacks in the raw input, otherwise a broken tokenizer passes vacuously. Limits: no comments, no raw-text elements (textarea/style/title), so it is conservative for this property but blind to those parsing modes.
4. **Cubic backtracking comes from two overlapping character classes.** `naam = [^\s/>]*` and `attrs = [^>"']` can both eat the same characters, so on `<ab` x N (no `>`) the engine tries every split: 800 repeats = 7.4 s. Atomic groups `(?>...)` on both make the quote-aware branch fail in one pass per start position; all sanitizer regexes also get the 3-argument constructor `new Regex(pattern, options, TimeSpan.FromSeconds(2))`; on `RegexMatchTimeoutException` the HTML is returned with `<` escaped (fail closed). Remaining cost for `<ab` x 20000 is quadratic-ish but sub-second at 60 KB, the timeout is the real guard.
5. **Show the new tests fail on the old code.** The old file was swapped back in (copy the new one aside first), the stray-quote rows and the `<ab` x 800 timing test went red, then the new file was restored and the suite rebuilt with `dotnet build --no-incremental`: 304/304.
6. **Check a sanitizer change against the real stored content, not only unit rows.** Read-only dump of all lesson bodies (232 English + 111 Swahili) through the live API, then a throwaway xunit probe (deleted before the commit): `SaneerHtml(x) == x` for all 343 (36 ms), and lesson 44 with the repair script's plan applied offline (its six `onclick` restored) also unchanged. This is what proves the follow-up data step (`tools/repair-codehub-lesson-glosses.py --apply` after deploy) will stick. The repair script can be imported with `importlib.util.spec_from_file_location` (hyphenated filename) to reuse its tables offline.

## Found on the side (not fixed here)

The older URL-scheme regex in the same sanitizer only matched quoted values without whitespace; a scheme followed by a space or tab, or written with a character reference, slipped past it. It predates the PR. The right fix belongs on the parsed attribute value (decode, strip control characters, check the scheme), inside the start-tag handling, and was filed as a follow-up task.

## Connections

- [[coachos-5827-swahili-lesson-translations-review-sweep-claim-false-sanitizer-eats-escaped-code-list-payload-bloat]] (where the escaped-code problem started)
- [[jengowork-agent-review-move-needs-busy-hop-comment-and-manually-linked-pr-evidence-gate-3833]] (board 8 move order used again: PR already linked, busy, comment, review + score in one PUT)

## Actionable Takeaways

- Reviewing or writing a tag regex: list the "no match" cases (stray quote, no closing `>`, `<` inside a tag) and check each ends in a strip, not a pass-through.
- Fallbacks that end at `<` are wrong for HTML tags; end at `>`.
- Every regex on a write path: atomic groups where classes overlap, a match timeout, and a fail-closed `catch`.
- Sanitizer tests = the reported rows + a seeded fuzz against a reference tokenizer + an idempotence check over real stored content.
