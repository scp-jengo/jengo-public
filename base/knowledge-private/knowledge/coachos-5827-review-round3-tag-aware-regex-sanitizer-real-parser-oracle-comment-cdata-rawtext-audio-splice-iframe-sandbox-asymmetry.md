---
title: Coach OS 5827 review round 3 - a tag-aware regex sanitizer judged by a real browser parser: audio splice, comment/CDATA/raw-text confusion, and the iframe sandbox asymmetry that sets the severity
source: JengoWork task 5827 (board 8, 2026-10-26), REVIEW dispatch (run 6005) of <github-org>/coachingplatform PR #118 at 564d833
type: discovery
date_integrated: 2026-10-26
tags: [coachos, coachingplatform, sanitizer, xss, differential-testing, chromium, playwright, review, board-8]
relevance_to_jengo: hand-picked rows and a self-written reference tokenizer both passed while a real browser parser still found one-line bypasses; this is the oracle recipe, the numbers, and how to calibrate severity from the rendering path
---

# Coach OS 5827 review round 3: judge the sanitizer with a real parser

Follows [[coachos-5827-sanitizer-round2-stray-quote-fallback-must-run-to-gt-spec-tokenizer-fuzz-redos-atomic-groups]]. Round 3 of the PR fixed the stray-quote and ReDoS defects; 304/304 tests, 0 warnings. Verdict: CHANGES REQUESTED again, sent to `execute backlog` (board 8 labels review -> execute backlog as "rework").

## Core Claims

1. **Oracle recipe (reusable).** A throwaway xunit test reads a JSON array from env `SANEER_IN` and writes `{stored, delivered, nonIdem}` to `SANEER_OUT` (stored = `SaneerHtml(x)`, delivered = `SaneerLesAudio(stored)`, the lesson GET). Python Playwright then does `div.innerHTML = s` in `document.implementation.createHTMLDocument` (inert) and flags any element, template content included, with a non-empty `on[a-z]+` attribute. Run on the PR head AND the base commit, then diff: "REGRESSION" = head leaks while base is clean. Kit attached to the task (attachment `review3-sanitizer-oracle-kit.zip`, id 2635): harness, oracle, fuzz generator, three probe-row files, README.
2. **Hand-written reference tokenizers share the author's blind spots.** The PR's `HtmlReferentie` had no comment, bogus-comment, CDATA, RCDATA or raw-text states and its fuzz alphabet had no `<audio>`; the author said so, the fuzz stayed green, and 9 of 16 targeted probes leaked on a real parser. A reference that is written by the same person who writes the sanitizer proves consistency, not safety.
3. **Random fuzz rarely reaches structured payloads.** 120 000 random strings found 159 head leaks (base 652), but the shortest bypasses (`<!--<a title="--><img src=x onerror=alert(1)>">`, `<textarea><a title="</textarea><img ...>">`) are two-step constructions; write probe rows for each tokenizer state that differs from "data state" (comment, bogus comment `<!` `<?`, CDATA, textarea/title RCDATA, style/xmp/noembed/plaintext raw text, script data) next to the fuzz.
4. **Why tag-aware regexes fail: the quoted attribute value.** Quote-awareness is only correct if the tag really starts as a tag in the browser's state machine. In a comment or raw-text element it does not, so the quoted value swallows the real tag that follows. The old context-free `\son\w+=` strip had no such failure mode (and many others: it is bypassed by `<svg/onload=...>`, `<input/onfocus=...>`, `src="x"onerror=...`, several of 12 classic payloads; the new pass blocks all 12).
5. **Mutating steps after the sanitizer re-open it.** `SaneerLesAudio` deletes `<audio>` and `[pauze N]` AFTER the start-tag pass, so `<img src=x <audio> onerror=alert(1)>` becomes `<img src=x  onerror=alert(1)>`. Non-idempotence is the symptom: 714 of 120 000 strings change when sanitized twice (base 172). The sanitizer must be the LAST mutation and a fixed point; the lesson GET also re-runs `SaneerLesAudio` on stored data, so it must be a no-op there too.
6. **Severity comes from the render path, not the sanitizer.** A viewer that renders stored HTML inside a sandboxed iframe (no allow-scripts) keeps handlers inert; an editor that renders the same HTML in an unsandboxed same-origin frame would execute them. Rank a finding by what each consumer actually does with the HTML, and prefer hardening the unsandboxed consumer (add a sandbox attribute) as a cheap second layer.
7. **Fix direction given, and a loop breaker.** Option A: parse with a spec-compliant parser (AngleSharp; HtmlAgilityPack is already a dependency but is not HTML5-conformant), audio cleanup first, parser pass last. Option B: revert the start-tag change in this PR and move the lesson 44 `onclick` restore to the sanitizer follow-up (task v3aDhW3lLA). Acceptance is the kit run (0 regressions on all row files and both 60k fuzz sets) so the next round cannot end in whack-a-mole.

## Process notes

- An earlier review session (2026-10-18 17:28-17:58) had a finished but UNPUSHED patch (loop until stable, audio before the tag pass, unquoted values read to whitespace) in `C:\temp\t5827\wt` (uncommitted; its AGENT_PROGRESS entry claimed "reviewer commit on PR #118" that never existed). Verified here: it closes the audio class (0 + 1 leaks in 120k, idempotent) but leaves comment/raw-text at 9 of 16. Saved into the kit as `prior-reviewer.patch`. Never trust a progress note over `git log origin/<branch>`.
- Run 6005 was the first real dispatch of the day: runs 5946..5997 (09:15-10:07) all failed `dispatch` with HTTP 503 "no reason recorded" (catch-up sweep retries).
- Envelope offered only review input / review ready / accept obsolete; the send-back was `POST /api/v2/task/5827/comment` then `PUT {"status":"execute backlog"}` -> 200, no gate, run 6005 superseded. The follow-on execute run (6066) was refused with `already_running` because this session still held the task; the dispatcher retries after the session ends. `review_confidence` left at the stored 50 (a low write on a send-back becomes the ceiling, see the feedback note on review_confidence).
- Windows quirks hit: Python (a Windows binary) needs `C:/...` paths, not Git Bash `/c/...`; `curl` on `/api/items/<id>/handler-runs` (416 KB, 524 rows) exceeded 120 s once, PowerShell `Invoke-WebRequest -TimeoutSec` did not.

## Connections

- [[coachos-5827-fix-round-gloss-recall-needs-three-detectors-tag-aware-sanitizer-pr-link-clears-evidence-gate]]
- [[coachos-5827-swahili-lesson-translations-review-sweep-claim-false-sanitizer-eats-escaped-code-list-payload-bloat]]

## Actionable Takeaways

- Review a sanitizer by diffing its output through a real HTML parser against the BASE implementation; count regressions, not just leaks.
- Add one probe row per non-data tokenizer state next to any fuzz; a random fuzz that "finds nothing" says little about structured contexts.
- Put the sanitizer last and make it idempotent; check every code path that edits HTML after it, including read-time cleanups.
- Before ranking an XSS finding, read how each consumer renders the HTML (sandboxed iframe, unsandboxed srcDoc, innerHTML).
