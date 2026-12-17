# Instinct Learning: an executable index on top of the reflection loop

## What this is

An instinct is one atomic learned pattern: `IF <trigger> THEN <action>`, with a confidence (0.3 to 0.95) and a scope (global or project). The reflection log remains the narrative; instincts are the executable index over it. Each session gets the top few instincts injected automatically at session start, so writing a lesson down is no longer the end of the loop.

Observation stays model-driven (the wrap-up step distils, quality over volume); only the injection is deterministic. There is no raw tool-call logging.

## Workflow (part of every wrap-up)

1. **Distil 0 to 3 instincts** from the session. Only patterns that would change a FUTURE session's behaviour; routine does not belong here. The trigger must be concrete enough to match. Example command shape: `instinct add --trigger "..." --action "..." [--project repo-name] [--confidence 0.5] --source "task or doc"`.
2. **Confirm or weaken** what was injected: useful, then confirm (+0.10, cap 0.95); wrong or noisy, then weaken (-0.15; below 0.30 the instinct is retired automatically).
3. **Promotion is automatic:** a project instinct confirmed in 2+ projects becomes global.
4. Never codify from a single observation: start at confidence 0.5 (below the injection threshold) and let confirmations earn it.

## Quality requirements

- Trigger = situation, action = behaviour. No vague advice ("be careful").
- One pattern per instinct; no lists inside the action.
- `--source` points at the document or task the instinct came from.
- Overlap with an existing instinct: confirm that one, do not add a duplicate.

## Tuning knobs (session-start hook)

Maximum number injected (default 6), minimum confidence (default 0.7), and one switch to turn the whole injection off.
