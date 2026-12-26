---
name: blowback-scan
description: Legal exposure check before recommending any public-facing action involving an adversarial relationship. Scans for assets, ammunition, brand exposure, and legal position shifts. Prevents recommending actions that could be used against the owner.
category: legal-defense
trigger_keywords: portfolio, publish, post, blog, LinkedIn, public, naam noemen, mention, announce, expose, website, press, social media, communicate with, email to, letter to, statement
auto_activate: true
proactive_detection: true
version: 1.0
created: 2026-04-17
---

# Blowback-Scan Skill

**Purpose:** Before recommending any public action in the context of an active dispute or difficult client relationship, run a structured legal exposure check. Catch what Jengo's IP-ownership analysis tends to miss: brand names, third-party assets, ammunition, and legal position shifts.


**The gap this closes:** Jengo correctly analyzes IP ownership but does not automatically check whether a recommended action uses the adversary's assets, strengthens their legal position, or hands them a new claim.

---

## When to Activate

### Auto-Detect

Activate before finalizing any recommendation that involves:
- Publishing anything public-facing (portfolio, blog, LinkedIn, press)
- Using a name, brand, product name, or description associated with a dispute party
- Sending communications to or about an adversary
- Making any public claim about work done for an active dispute client
- Announcing legal action or strategy publicly

### Manual Invocation

`/blowback-scan` — run the full 5-gate check on any proposed action.

---

## The 5-Gate Check (ABCDE)

Run ALL five gates before recommending any public action in an adversarial context. One NO = stop and redesign.

---

### Gate A — Asset Ownership
*Does this action use anything that belongs to, or is primarily associated with, the adversary?*

Check:
- Brand names and product names (even if you built the product)
- Trademarks, domain names, logos
- Client lists or client relationships
- Internal documentation, proprietary processes
- Their employees' names or roles


**Rule:** If the adversary would recognize it as "theirs" regardless of who created it → it's their asset. Do not use without explicit permission or legal clearance.

**Redesign:** Describe the work functionally without the adversary's identifying names.

---

### Gate B — Blowback Claims
*What new legal claims does this action create for the adversary?*


Common blowback vectors:
- **Trademark infringement** — using their brand name commercially
- **Unfair competition** — associating yourself with their products to attract their clients
- **Defamation** — any implicit or explicit negative claim that isn't provably factual
- **Breach of confidentiality** — disclosing names, details, or relationships that may be protected even without a signed NDA (implied confidentiality in business relationships)
- **Interference with business** — actions that could be framed as damaging their client relationships

**Rule:** List every possible claim. If any of them have >20% merit regardless of ultimate outcome, the action needs redesign or legal clearance first.

---

### Gate C — Claim Consistency
*Does this action make a claim the owner can fully defend in court if challenged?*

Public statements become evidence. Check:
- Is every implied claim (not just explicit) fully defensible?
- Does this action imply ownership of something disputed?
- Does it imply a relationship, exclusivity, or status that could be contested?
- Could any phrasing be read as admitting something that weakens the owner's legal position?

**Rule:** If defending the statement in court would require disclosing something the owner would rather not disclose → redesign the phrasing.

---

### Gate D — Dispute Dynamics
*Does this action shift the legal or psychological balance of power in an active dispute?*

Check:
- Does this give the adversary new evidence of any kind?
- Does it reveal the owner's strategy, concerns, or priorities?
- Does it escalate in a way that triggers the adversary to act sooner or harder?
- Does this strengthen or weaken the owner's negotiating position?

**Rule:** Any action that reveals strategy or feeds the adversary's escalation is off-limits until the legal matter is resolved or the relationship is fully terminated with no further exposure.

---

### Gate E — Exit Path
*If this turns out to be a mistake, can it be undone?*

- Can the content be removed/retracted without making things worse?
- Has it already been indexed, archived, or screenshot?
- Does removing it create a "Streisand effect" that draws more attention?

**Rule:** If the action is irreversible AND any of Gates A–D raised concerns → require explicit user sign-off before proceeding. Never recommend irreversible public actions in adversarial contexts without flagging this explicitly.

---

## Safe Alternatives

When a proposed action fails the scan, offer a redesign that achieves the same goal without the exposure:

| Risky version | Safe version |
|---------------|--------------|
| Use adversary's brand name | Functional description ("AI platform for lead qualification") |
| Name the client | "A B2B SaaS client" |
| Claim ownership of disputed product | "Built as lead developer under freelance contract" |
| Announce legal action | File silently, say nothing publicly |
| Public call-out post | Document privately, let overplay accumulate |

---

## Related Files

- `jengo-knowledge-private/patterns/legal-safeguards.md` — existing legal communication patterns
- `jengo-system-private/CLAUDE.md` — Legal Safeguards auto-load section
