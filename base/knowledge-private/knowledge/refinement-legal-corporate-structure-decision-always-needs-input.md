---
name: refinement-legal-corporate-structure-decision-always-needs-input
description: A ticket asking to choose/establish a legal entity (BV vs. cooperative, KvK registration) is a distinct always-needs_input class distinct from pitfall #190's SaaS-account/recording gate — there is no code tail at all, ever, in any repo
metadata:
  type: knowledge
  origin_task: 869efuc2j (a client project, "Rechtsvorm bepalen voor platformexploitatie: BV vs. cooperatie")
  created: 2026-08-09
---

## Pattern

Pitfall #190 in `skills/clickup-refinement.md` already establishes: when the verified remaining gap after refinement is a physical/business action no agent can ever perform (record a named person's voice, buy a paid SaaS account), write the full Definition of Ready but always land on `needs input`. Task 869efuc2j is a distinct sub-species of that same family, worth naming separately: **choosing and establishing a legal entity** (which corporate form — BV vs. cooperative — will own/operate a platform and bear liability for its transactions, followed by Chamber of Commerce/KvK registration).

The distinguishing trait vs. every pitfall #190 example so far (ElevenLabs voice clone, GTM analytics account): those all had SOME code tail (fill a config value, add a tracking snippet) even though the account/asset itself was the human-only blocker. A legal-entity-formation ticket has **zero code tail in any repo, at any stage** — there is no config value, no API key, no snippet that becomes relevant once the entity exists. The entire lifecycle (get legal/notary advice, decide the form, sign incorporation documents, register with KvK) happens outside any codebase Jengo can touch, and no future technical task depends on *how* the entity was formed — only on the resulting invoicing name, which is a business fact, not a technical one.

## Why this still needs the full DoR + `needs input`, not a shortcut

Same reasoning as the pure-physical-business-action pattern: Problem/Solution/Done-when/How-to-test/How-to-review still make the ticket scannable, and Done-when gets a genuinely checkable acceptance criterion ("KvK-uittreksel toont de nieuwe rechtspersoon; testfactuur op naam van de rechtspersoon is op te stellen") even though nothing in it is machine-checkable by CI. Routing to `needs input` instead of `refined` is correct because picking a legal form carries real liability consequences (BV limits personal liability; a cooperative has different governance/member-liability implications) — an agent choosing on the owner's behalf, or implying the ticket is implementation-ready, would be actively harmful, not just premature.

## Detection

Signals this is the legal-entity-formation sub-species (as opposed to a generic business decision or SaaS-account gate):
- Ticket mentions choosing between named legal entity types (BV, cooperatie/coöperatie, stichting, eenmanszaak, VOF) for who "owns"/"operates"/"is liable for" a product or platform.
- Ticket mentions a chamber-of-commerce-style registration (KvK in NL) as part of Done-when.
- No named codebase, config file, or API integration is implicated anywhere in the ticket — a `git grep`/Explore pass confirms zero hits, because there's genuinely nothing to grep for.

## Related-ticket check

Sibling tickets on the same list/product that presuppose a chosen legal entity (e.g. "draft Terms & Conditions naming the liable party," "set up the invoicing address") are downstream dependents, not duplicates — name them in Technical notes as depending on this same decision rather than duplicating the decision into each one. Real example: 869efuc4m ("Algemene Voorwaarden B2C: annulering, aansprakelijkheid, geschillen") on the same a client project list depends on 869efuc2j's outcome — the T&C can't name a liable legal person until one exists.

**Downstream dependents stay `refined` with a HARD PREDECESSORS gate — they do NOT inherit the `needs_input` disposition (2026-08-09, task 869efuc05).** Confirmed on a second, deeper link in the same chain: 869efuc05 ("Klachten- en escalatiepad") names 869efuc4m (AV) and 869efuc4g ("Deelnemersovereenkomst opstellen...", also backlog) as HARD PREDECESSORS — both of which themselves ultimately trace back to 869efuc2j's still-`needs input` legal-entity decision (the AV can't name a liable party, and a participant agreement's recourse/regres clause can't specify who the counterparty is, until the entity is chosen). Despite this transitive chain running through an unresolved human decision, 869efuc05 was refined normally (not escalated) — consistent with the general multi-level-foundational-dependency rule (`refinement-multi-level-foundational-dependency-vs-single-sibling-capability`, if present, or the inline skill guidance: "multiple missing-foundation predecessors on a bulk-imported roadmap is sequencing... NOT automatically a the owner-confirmation gate"). The rule to escalate to `needs input` applies only to the ticket that IS the open decision itself (869efuc2j) — every ticket that merely depends on that decision's output, however many hops away, stays `refined` with the chain named in Technical notes/HARD PREDECESSORS. Don't re-litigate this per downstream ticket; check whether the ticket itself contains an open decision (picking between named options) before escalating — a ticket whose Solution is already fully specified (no "kies tussen X of Y" language) is sequencing, not a decision gate, even when its predecessor chain eventually bottoms out at one.

See also: pitfall #190, `knowledge/refinement-pure-physical-business-action-zero-technical-tail.md`.
