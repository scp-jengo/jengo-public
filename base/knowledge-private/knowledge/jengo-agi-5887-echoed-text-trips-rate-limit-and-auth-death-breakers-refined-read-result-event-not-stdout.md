# Echoed agent text must not trip rate-limit and auth-failure breakers (refined, 2026-10-19)

Security-scan intake (medium). Refined to a spec.

## Pattern
- The failure detectors substring-matched the whole stream-json stdout, which echoes task text, transcripts and files the agent
  read. A match armed a fleet-wide backoff or counted an "instant death", so anyone who could put the right phrase in text the
  agent reads could pause the fleet.
- A previous fix only pruned phrases, which never closes the class.

## Spec choice
Trust only the last result event (error flag, API status, result), the synthetic assistant error field, and stderr; never English
phrases inside JSON string content.

## Lesson
Any detector that scans a transcript for failure phrases is injectable by whoever writes text the agent reads. Parse structure, do
not grep prose.
