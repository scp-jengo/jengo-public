---
title: Green tests and mounted UI can still hide gaps between an umbrella plan's rules and the code
type: lesson
tags: [engineering, review, process]
---

# Green tests and mounted UI can still hide gaps between an umbrella plan's rules and the code

An umbrella task for 18 steps had been re-verified several times at the aggregate level (services exist, over a thousand tests green, UI mounted). Reading the plan's rule table against the actual rule classes still found four gaps: rules meant to apply only below a domain-rating threshold were flat for every site, and the stored rating was read by nothing; a phase concept only computed verdicts and set no ceilings; one rule had no enforcement at all because its mechanism had been deferred to a step that became something else; planned per-wave feature flags did not exist.

Every earlier check missed it because each step had "locked the numbers as config-only" with a later step to wire them, and the later step never did.

For an umbrella, walk the plan's policy table row by row against the code and ask for each: what reads this value, and what enforces this rule? Config that has no consumer is a gap, however green the suite.
