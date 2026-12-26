---
title: Coach OS 5827 PR #118 review - a quote-aware "real tags only" sanitizer regex fails OPEN on a stray quote and goes cubic on unterminated tags
source: JengoWork task 5827 (board 8, 2026-10-18), REVIEW dispatch on <github-org>/coachingplatform PR #118 (commit e8797bb); verdict CHANGES REQUESTED, review_confidence 50
type: discovery
date_integrated: 2026-10-18
tags: [coachos, coachingplatform, sanitizer, xss, regex, redos, review, content-migration, board-8]
relevance_to_jengo: a fix that narrows a blunt global sanitizer to "real tags only" is the classic place to lose the fail-closed property; shows how to prove it with a before/after probe and how to hand the implementer a validated fix instead of a vague complaint
---

# PR #118 review: narrowing a blunt sanitizer made it fail open and slow

Follows [[coachos-5827-swahili-lesson-translations-review-sweep-claim-false-sanitizer-eats-escaped-code-list-payload-bloat]] (round 1: the global `\son\w+=` regex ate `onclick` in HTML-escaped sample code) and [[coachos-5827-fix-round-gloss-recall-needs-three-detectors-tag-aware-sanitizer-pr-link-clears-evidence-gate]] (round 2: the implementer's tag-aware rewrite).

## Core Claims

1. **Quote-aware tag matching is fail-open.** The new `StartTagPatroon` (`<name` + attrs where a quoted value may contain `>`) finds NO tag when a single stray quote unbalances the attribute list, and the whole tag then passes through untouched. `<img src=x" onerror=alert(1)>` kept its `onerror` (the old global regex stripped it); same for `<img alt=a'b onerror=...>`, `<b " onclick=...>`, `<img src=x onerror=alert(1) ">`. Browsers split attributes on whitespace and do not care about a quote inside an unquoted value, so the handler fires. The old blunt regex was ugly but fail-closed; narrowing it traded a false positive (escaped sample code) for a false negative (stored XSS from user-authored content).
2. **Overlapping character classes make the failing case cubic.** `naam` (`[^\s/>]*`) and `attrs` (`[^>"']`) can consume the same characters, so a failed match backtracks over every split. `"<ab" x N` with no `>` anywhere: 14 / 118 / 881 / 7398 ms at N = 100 / 200 / 400 / 800. Normal HTML (8000 tags) was ~25 ms, so tests and a clean-corpus run never see it; only a crafted or truncated body does. `SaneerHtml` is on the lesson create/update, `/inhoud` and `/vertalingen` PUT paths. Hung the throwaway test host at ~300 s CPU on a 60 KB probe before I scaled it down.
3. **A validated fix beats a vague "please fix the regex".** Prototype (checked in a throwaway test, not pushed): one alternation `<name attrs>` | `<letter[^<>]*` (a blunt "broken tag" fallback that strips handlers the old way), atomic groups on `naam` and `attrs`, a 2 s match timeout (fail closed by encoding `<`). Replayed the PR's own KEEP/STRIP cases (13) unchanged, all 7 bypass variants stripped, `"<ab" x 20000` = 0.4 s. The implementer gets an exact table of failing inputs and a design known to satisfy their own tests.

## How the review reached it (reusable)

- Run the PR's sanitizer next to a re-created copy of the OLD regex on adversarial inputs and print IN / NEW / OLD per line; any row where NEW keeps what OLD removed is a regression, no CVE hunting needed.
- Scale the performance probe geometrically (100, 200, 400, 800) with a hard `Task.Wait` timeout and an exit; a single big input just hangs the test host (kill only the PID whose command line contains the worktree path, never by image name).
- Data side of the same review: independent English-residue detector = Swahili-specific vocabulary built from the 111 live Swahili variants minus an English reference corpus (knowledge notes + the JavaScript course, which never had Swahili), run over visible text outside `pre/code/textarea`; second pass with Swahili function words. Both left only quoted sample strings, proper nouns and gloss-carrying loanwords, so the data claim held while the code claim did not.
- Python lessons with 11 vs 10 headings (EN vs SW) are a CodeHub source asymmetry (`sw-content` lacks "Key VS Code Shortcuts"), not a migration loss; check the source API before calling a count mismatch a defect.

## Connections

- [[coachos-bundles-5829-refined-no-rules-open-rule-and-group-access-put-replace-all-trap]]
- Same family as the "set-membership exemption" and "fail-open default on pre-existing records" checks in the review prompt: a safety property that was implicit in a blunt mechanism disappears when the mechanism is made precise.

## Actionable Takeaways

- When replacing a global strip/escape with a parser-ish regex, require a test for the MALFORMED input class (stray quote, unterminated tag, nested `<`) and a fallback that is at least as aggressive as the old rule on anything the precise matcher cannot parse.
- Any new regex over user-controlled HTML needs atomic groups or non-overlapping classes plus a match timeout; test the failing path (no `>`), not only the matching path.
- Open at hand-off: merge + deploy of PR #118 after the sanitizer fix, then re-run the content repair script once to restore the attributes the old sanitizer stripped.
- Operational note: the local `jengo-knowledge-private` clone is far diverged from origin (559 ahead / 1526 behind at 2026-10-18); knowledge from this review was pushed from a scratch clone, and the round-2 note above exists only in the local clone until someone reconciles it.
