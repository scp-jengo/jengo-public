---
title: Refining "insecure hardcoded default" security findings as fail-fast-at-startup fixes, distinct from the leaked-credential shape
source: Security-scan refinement batch (client project)
type: discovery
date_integrated: 2026-09-30
tags: [security, refinement, fail-fast, configuration]
relevance_to_jengo: Reusable refinement shape for any "compiled-in insecure default value" security-scan finding, distinct from a "real credential already leaked" finding.
---

# Insecure hardcoded defaults need a fail-fast fix, not a value swap, and the deploy template must be checked first

## Core Claims

1. A scan flagged an options class whose signing key and seed account passwords had usable property-initializer defaults compiled into the binary. With the standard configuration binder, an absent config key keeps the class default, so a deployment that forgets to set the key does not fail: it silently runs with a publicly known value.
2. This is a different finding class from a leaked real credential. There, a real identity's real secret was exposed and the fix needs a human-owned rotation step. Here nothing real has necessarily leaked: the fallback is a generic placeholder, so the correct fix is a code change (remove the usable default, fail fast if the real value is missing), fully agent-doable, no split ownership needed.
3. Before recommending a fail-fast startup check as risk-free, check whether the fix could itself cause an outage: if the production config template already uses a placeholder (`${VAR}` style) that a deploy step must substitute, a silently failing substitution would turn the silent security hole into a hard startup crash. This is the same class of bug as a deploy leaving a literal placeholder in a production config file and taking the whole site down.
4. Resolution in the refined spec: do not skip the fail-fast fix because of this risk (the security value is real). Add an explicit pre-merge Done-when item naming the template line and asking the reviewer to confirm real substitution happens at deploy time, so the risk is surfaced once and not silently inherited.

## Key Concepts

- Two structurally different "hardcoded secret" shapes need different templates:
  - Leaked real credential: scrub tracked files, rotate (human action), possibly scrub git history (human action).
  - Insecure compiled-in default: remove the usable default and add fail-fast validation at startup. Fully agent-doable, unless the fallback is confirmed live somewhere in production.
- Before shipping a fail-fast validation as "purely additive safety", check whether any deploy environment relies on template substitution for the validated field; a substitution failure converts the fix into a new outage vector. Search the deploy/env folders for the config key name before writing the Done-when list.

## Actionable Takeaways

- For a "hardcoded insecure default" finding: fail-fast validation at startup, target effort in the small single-digit range.
- Always search deploy/env folders for the exact key name first; if production templates it, add a pre-merge item to confirm substitution is reliable.
