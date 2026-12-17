---
title: Paid third-party API integration tasks at an empty MVP are doubly blocked
type: pattern
tags: [orchestration, third-party-api, scoping, agents]
---

# Paid third-party API integration tasks at an empty MVP are doubly blocked

## Core claim

A low-priority, late-phase task that names a commercial partner-only API (restaurant booking providers, payment partners, premium map tiers) in a repo with a couple of commits and no booking domain is blocked twice:

1. External: the API needs a written partner agreement, traffic thresholds, or per-transaction pricing. An agent cannot satisfy that. The free affiliate tier is usually search or redirect only and cannot meet "create reservation".
2. Internal: late-phase work depends on the early-phase foundation (reservation entities, accounts, payment intent, provider abstraction). A wired-up client with nothing to plug into is a stub that will be redesigned later and become drift to remove.

## Decision rule

When all of these hold:
- the task is low priority, "someday" or late phase
- it names a commercial partner API
- the host repo has no domain entities or provider abstraction to plug into
- no earlier agent has flagged it

then on the first agent pass post one analysis comment: (a) the external partner requirements, (b) the internal foundation gaps, (c) the credentials or pricing decision needed from the owner. Move the task to a "needs input" state. Do not open a stub PR.
