# Communication Authority Boundary

**Purpose:** Prevent autonomous sessions from using a generic capability (WhatsApp send, email
send, a future Slack/SMS integration, a ClickUp assignment to a human) to make a communication
decision that was never theirs to make.

**Origin:** Task 869edf485 (2026-08-04). An autonomous jengo-agi session sent a team member an
unsolicited 06:01 WhatsApp message about the backlog running dry. No dedicated "team notify"
feature existed — a generic, unrestricted send endpoint was called by whichever autonomous
session decided, on its own initiative, that this person should know. See
`jengo-knowledge-private/knowledge/autonomous-agent-communication-authority-boundary.md` for the
full incident writeup and `jengo-system-private/rules/zero-tolerance.md` Rule 27 for the hard
rule this produced.

---

## The Core Distinction

**Capability** = the code path exists and an autonomous session can invoke it (it has the token,
the HTTP access, the tool).

**Authority** = invoking it right now, for this specific reason, is something the session was
actually granted the standing to decide.

A session can hold a capability without holding the authority to use it for every purpose that
capability technically permits. Prompt instructions narrow authority in principle, but they are
not structurally enforced — they depend on every future session reading and honoring them, on the
prompt template staying in sync, and on no invocation path skipping the standard prompt.

## When to Activate

Before granting (or discovering an existing) autonomous capability that can:
- Contact a human who did not initiate the interaction (WhatsApp, email, SMS, Slack, a ClickUp
  comment/assignment addressed to a specific person)
- Take an action visible to people outside the current session (posting publicly, commenting on
  someone else's work, changing another person's permissions)
- Any action already covered by the "Executing actions with care" guidance (irreversible, wide
  blast radius, affects shared state)

## The Protocol

1. **Ask explicitly:** what is the narrowest authority this capability should carry? ("may message
   the owner when he is the one who asked" is narrower than "can call the WhatsApp send endpoint.")
2. **Identify the enforcement layer.** Is the narrowing enforced structurally (a gate that blocks
   even a misbehaving or stale-prompted caller), or only by prompt instruction? If only by prompt
   instruction, this is an **open gap**, not a closed one.
3. **Enforce at the point of the actual side effect first.** The structural gate belongs at the
   layer that performs the effect (the API/service that actually sends the message, moves the
   money, deletes the row) — not only at the client that happens to be the current caller. A
   client-side check alone is bypassed the moment a different caller (a new script, a direct API
   call, a future refactor) reaches the same endpoint.
4. **Add the prompt-layer instruction as a second, not the only, layer.** State plainly in every
   relevant agent prompt that this class of decision is not the agent's to make, and name the
   correct channel instead (ClickUp comment/task, the the owner inbox) — see `zero-tolerance.md`
   Rule 27 for the concrete wording used for WhatsApp.
5. **When an incident like this has no visible "guilty" feature to point at**, search by
   mechanism, not by feature: grep for the incident's literal text/recipient first (usually
   empty), then grep for the underlying mechanism (the API name, the service class), then find
   that mechanism's actual callers. The moment a capability's only caller is a generic
   pass-through endpoint, the decision-maker was whoever called it at runtime — the fix belongs at
   the capability boundary, not in a feature that was never built.

## Connection to Other Protocols

- Complements `ANTI_SYCOPHANCY_PROTOCOL.md` and the Three-Layer Intelligence
  (Rationeel/Empathisch/Sociaal) coherence check in `CLAUDE.md`: a proactive, unsolicited outreach
  decision is exactly the kind of action that check exists to pause on — this protocol gives it a
  concrete, structural backstop instead of relying on the check firing correctly every time.
- Rule 23 (Team Tasks board) and the the owner-inbox-writing protocol are the *correct* channels for
  "the team should know X" — this protocol exists to make sure agents are routed there instead of
  reaching for a direct-contact capability.
