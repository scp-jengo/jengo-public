# SEO God pSEO Velocity umbrella (task 319): green tests and mounted UI still hid four plan-vs-code policy gaps

## What happened

Task 319 is the umbrella for 18 velocity steps. It had been re-verified four times at the
aggregate level ("services exist, 399+253 tests green, surfaces mounted") and once at the
"is every seam wired" level (QA 2026-08-26). All of that was true on 2026-09-24 too: build
clean, 1106 + 1095 backend tests, 307 vitest, every service/controller/component present and
mounted. The umbrella was still not what the plan describes.

Reading the plan's own rule table (section 2 and 3) against the rule classes showed:

- R1 and R3 are meant to hard-block only below DR 30. `SprintCapRule` and `CooldownRule` are
  flat for every website. `Website.DomainRating` is stored, editable, and read by nothing in
  `SEOGod.Services`. `PagesPerSprintCapHighDr` / `HighDrThreshold` are validated config with no
  consumer (the option's own doc comment says "a later step wires the DR-based tier selection").
- The phase is meant to set ceilings and hard/advisory behaviour. `PhaseService` only computes
  advance/regress verdicts; `PhaseOptions` is config-only.
- R2 (< 200 files/commit) has no enforcement at all; the mechanism was deferred to "Step 5",
  which became GSC ingestion. The runbook still draws R2 as a guard gate.
- Per-wave feature flags in the plan do not exist in code.

## Why every earlier check missed it

Step 1 locked the numbers as "config-only, a later step wires runtime enforcement". Each later
step then built its own feature and none owned the wiring. Tests pass because each rule is
tested against the behaviour it does have. "Class exists + tests green + component mounted"
cannot detect a policy that was never written down as a task.

Same family as [[seo-god-velocity-alert-service-shipped-unwired-298]] and
[[umbrella-task-contract-pattern]], one level up: there the service was unwired, here the
*policy* is unwired.

## Also: a fabricated "Implementation plan" comment

A 2026-09-10 comment on the umbrella proposed `PseoMaxPerDay = 3`, 800-word templates and a
60%-shared-content validator, citing "Zovo One findings" that are not in the task description or
the in-repo plan, and a "pSEO BatchPublisher" that does not exist. `git grep` for the names on
develop returned nothing. It was not implemented.

## How to apply

- To verify an umbrella, walk the plan's rule table line by line and find the runtime consumer
  of every knob: `grep` each option property for a non-test, non-validator reader. A validated
  option nobody reads is the signature of a gap.
- Do not "close" such gaps by wiring them: DR tiering loosens live enforcement and phase
  ceilings tighten it for existing sites. File one backlog task with the evidence and a
  recommendation (here task 4054), and correct the operator docs so they stop overstating.
- Verify a planning comment's named classes and options exist before treating it as a spec.
- Access: `gh` for owner/seo-god needs the vault entry token (a `ghp_`
  classic PAT now); the ambient <ambient-account> token returns an empty PR list, not an error.

Task 319, PR #888 (docs), follow-up task 4054.
