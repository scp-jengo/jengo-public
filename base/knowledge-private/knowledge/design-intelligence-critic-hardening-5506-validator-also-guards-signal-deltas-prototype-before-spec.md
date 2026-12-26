---
title: Design Intelligence critic hardening (task 5506) - the delta validator also guards the critic's own deltas, so tightening it needs a carve-out
source: task 5506 refinement, <github-org>/design-intelligence (JengoWork board 85), follow-up to 4829 / PR #1
type: tool
date_integrated: 2026-10-13
tags: [design-intelligence, visual-critic, validator, refinement, prototype-before-spec, jengowork]
relevance_to_jengo: Whoever implements 5506 (or any later validator change) hits the coupling below; a refinement that skipped the scratch prototype would have shipped a spec whose literal fix breaks an existing test.
---

# Critic hardening 5506 - what the refinement found

## The coupling the ticket did not mention
`delta_problems()` in `critic/validate.py` is applied to model replies AND to the deltas the critic's own deterministic
signals emit (`test_every_signal_delta_is_concrete_enough_for_the_model_validator`, plus the browser variant on real pages).
Five signal deltas are phrased as one-sided bounds: "left edge at x=0 or more", "top at y=Npx or less",
"N words or fewer", "start at y=Npx or lower". Today they pass the alternatives check only because a digit counts as
"measurable". The ticket's fix (digits stop counting for vague wording) is not enough for "56px or 48px" - that example
also passes through the alternatives check, which has the same digit exemption - and fixing it naively rejects the five
bounds. Carve-out that worked in the prototype: strip `or more|less|fewer|lower|higher|greater|smaller|larger|equal`
before searching for "or", and keep quoted copy exempt (an existing test pins `'"We renovate kitchens" or a similar line'`).

## One regex, four jobs
`_MEASURABLE` is used for the vague-wording exemption, the alternatives exemption, the "measurable" requirement of
resize/move/align/recolor/crop and the "too thin" check of content actions. Split it into a value pattern (digit, hex colour,
CSS declaration, quoted copy) and a selector pattern (.class, #id, tag); only the requirement of the measured actions may
accept the selector pattern. Known leftover by design: on resize, "bigger button" still passes because the tag name "button"
counts as a selector.

## Other facts confirmed against origin/develop
* signals.py crop loop `break`s after its first finding, so an ignored skip link must be filtered with `continue`; otherwise
  a skip link earlier in the document would hide a real crop later in it.
* snapshot.py `selector()` adds `:nth-of-type` only when an element has no classes. Real Chromium output for three
  `div.card > p` was the identical `#m > section.cards > div.card > p` three times; an off-screen skip link reports x=-9999, w=97.
* "213 critic tests" is the whole `tests/` folder (`python -m pytest tests` = 213 passed); `tests/critic` alone is 121.
* A flaky `test_urllib_transport_never_follows_a_redirect_so_the_key_stays_put` (VisionUnavailable) failed once during a
  prototype run and passed on re-run - treat a single failure of that test as environmental until it repeats.

## Technique: prototype the ticket's own fix in a scratch copy before writing the spec
The local base clone sat at the initial commit, so: `git fetch origin`, then `git archive origin/develop | tar -x -C <scratch>`
(no worktree, base repo untouched), `pip`-free `python -m pytest tests` (the package uses `pythonpath = ["src"]`), apply the
proposed change, run the suite. Four tests failed on the first naive attempt, which is exactly the information the spec needed.
Cost: about ten minutes, no repo state. Same spirit as probing the real model before approving a vision prompt (see the 4829 note).
Reconfirmed trap while doing it: a quoted Bash heredoc halves backslashes, so a Python patch written that way turned `\b`
into a backspace character inside a regex and the result looked plausible until printed; write patch scripts with the Write tool.

## Connections
`design-intelligence-visual-critic-4829-rubric-examples-get-copied-playwright-pin-board85-transitions.md` (what the critic is),
`bash-tool-quoted-heredoc-halves-backslashes-use-write-tool.md` (memory note, same trap).
