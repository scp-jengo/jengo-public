---
title: A deploy verification gate must check against a known-good external truth, not the artifact's own declared config
source: task 869edf3na (whatsappbridge, deploy pipeline hardening), 2026-08-04
type: pattern
date_integrated: 2026-08-04
tags: [deploy, verification, ci-cd, self-consistency-bug, testing]
relevance_to_jengo: Jengo writes deploy/build verification gates across many repos as an
  autonomous agent; this is a subtle correctness bug class that passes a naive test and only
  surfaces when you deliberately test the exact historical failure the gate was built to catch.
---

# A deploy verification gate must check against a known-good external truth, not the artifact's own declared config

## Core Claims

1. A verification gate that reads "what the config says the value should be" and then checks
   "does the build output contain that value" is a **self-consistency check**, not a
   **correctness check** — it passes even when the config itself is wrong.
2. This bug class is invisible under the obvious test (missing config file → empty value →
   gate correctly refuses) and only surfaces when you test the *other* known failure mode
   (config file present, but wrong value).
3. The fix is to hardcode/derive the known-good value from a source outside the artifact being
   validated (a constant, a previous known-good deploy, an external registry) and validate the
   config against THAT before using the config's own value for anything.

## Key Concepts

- **Self-consistency check**: gate logic of the shape `expected = read_from(artifact_input); assert artifact_output contains expected`. Structurally cannot catch "artifact_input itself was wrong."
- **Known-good external truth**: a value that does not derive from the thing being validated — e.g. a hardcoded production URL constant, not `Frontend/.env.production`'s own `VITE_API_URL` line.

## Architecture / Mechanism

Concretely, in `deploy/deploy.py` (whatsappbridge repo), the first draft of the frontend
bundle gate was:

```python
def _required_api_url():
    if not ENV_PRODUCTION_FILE.exists():
        return PUBLIC_URL  # fallback only on missing file
    for line in ENV_PRODUCTION_FILE.read_text().splitlines():
        if line.startswith("VITE_API_URL="):
            return line.split("=", 1)[1].strip()  # BUG: trusts the file's own value
```

Then `verify_bundle_has_api_url(dist_dir, required_url)` checked the built JS for
`required_url`. Testing scenario 1 (file missing) correctly refused. Testing scenario 2 (file
present but containing the exact historical bug — `VITE_API_URL=...:5001`, the actual
2026-03-08 incident that this whole task existed to prevent a repeat of) **passed** — because
`required_url` was derived FROM the wrong value, so "bundle contains required_url" was
trivially true. The gate was checking "did vite embed what the file said" (always true if vite
works), not "does the file say the right thing."

Fix: split into two independent checks, in this order:
1. `_validate_env_production()` — read the file, compare against `PUBLIC_URL` (a hardcoded
   constant elsewhere in the script, the actual known-correct production URL), raise
   `DeployAborted` immediately if they don't match exactly. This alone catches both the
   missing-file and the wrong-value case, before a build even runs.
2. `verify_bundle_has_api_url(dist_dir, PUBLIC_URL)` — AFTER building, independently confirm
   the build tool actually embedded it (catches a vite/build-tool-level failure to pick up the
   env file, which check 1 alone wouldn't see).

## Implications for Jengo

- Whenever writing a build/deploy verification gate: identify every historical incident the
  gate is meant to prevent, and write one adversarial test PER incident before considering the
  gate done. "Missing file" and "wrong-but-present value" are different failure modes and need
  different test cases — passing one does not imply the other passes.
- When a gate's "expected value" is computed FROM the same artifact it's about to validate,
  stop and ask: is this checking correctness, or just checking that two derivations of the
  same (possibly wrong) input agree with each other?
- This generalizes beyond deploy scripts: any validation of the shape "read config → check
  output matches config" has this hole. Config itself must be validated against an external
  truth first.

## Connections to Existing Knowledge

- Related to the broader "VERIFICATION GATE" discipline in ClickUp task execution (claiming
  done without adversarial testing of the actual historical failure mode is the same root
  cause class as unverified-completion-claim task boomerangs).

## Actionable Takeaways

- Before shipping any gate/check script, explicitly test it against BOTH: (a) the "obviously
  missing/broken" case, and (b) a "quietly wrong but present" case that matches a real
  documented past incident. (b) is the one that gets skipped by default and is where this bug
  hid.
