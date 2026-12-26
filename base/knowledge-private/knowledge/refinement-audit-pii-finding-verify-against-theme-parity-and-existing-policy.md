---
title: A REST-exposure "PII leak" audit finding needs two extra checks beyond the code citation - frontend parity and an existing app-level data-classification policy
source: refinement task from a security audit batch
type: pattern
date_integrated: 2026-08-01
tags: [clickup-refinement, security, wordpress, audit-verification, data-classification]
relevance_to_jengo: sibling pattern to refinement-audit-ticket-mechanism-claim-unverified.md (verify mechanism claims) - this one is about verifying SEVERITY/SCOPE claims on a "leaks PII/financial data to anonymous visitors" finding before carrying it into a refined spec at face value
---

# A REST PII-leak finding can be simultaneously understated AND overstated - check both directions

## Core Claim

When an audit says "the REST API exposes field X to anonymous visitors, and X is financial/PII data," that citation (a post-meta field registered as visible in REST, no auth callback, no response filter) can be code-accurate while the *severity/scope* framing is still wrong in two opposite directions at once:

1. **Understated** - if the SAME data is also rendered unconditionally by the public-facing frontend/theme, the REST API is not the only leak, and a REST-only fix (exactly what the audit's own recommended fix proposed) leaves the leak fully intact via the page itself.
2. **Overstated** - most of the individual fields named in the finding may already be intentional, deliberately-designed public content (with no gate anywhere in the app), so treating the entire named list as an equally severe leak inflates the fix's real scope and can produce Done-when criteria that "fix" data the product was always meant to publish.

Both directions require going outside the cited file: (1) needs reading the theme/frontend template that renders the same post-meta fields; (2) needs searching for a cross-application data-classification signal (a dedicated filter/redaction class, its tests, its doc comments) that tells you which fields the team has *already* declared sensitive elsewhere.

## What Happened

A refinement task derived from an audit named about nine fields (prices, invoicing, agent and customer details, identifiers, location notes) plus several JSON blobs as exposed through a custom post type's REST endpoint.

Reading the theme template (via `git show origin/develop:...`, since the local checkout was far behind) showed that every one of those fields was already echoed unconditionally on the public detail page, with no login or capability gate anywhere in the file. A live request against the public test site confirmed it for a price field, matching the REST response byte-for-byte.

That could have been read as "the whole finding is a false positive, it's already public everywhere" - except a grep for a pre-existing price-redaction pattern surfaced a dedicated, heavily-tested visibility-filter class in the backend: its doc comment states that only privileged roles may see the actual value and every other caller gets null, applied across every other read path of the manager app (export, history, approvals, chat/LLM tools). No equivalent class or policy existed for the other field groups.

That one class resolved both directions of the ambiguity at once: the price fields are a confirmed, explicit, cross-application policy violation (understated by the original finding - it is not REST-only, the theme independently violates the same rule), and the other fields are, by the absence of any equivalent policy plus their extensive dedicated UI treatment, most likely intentional public content (overstated by the original finding, which named them at the same severity as price).

## Actionable Takeaway (Protocol Change)

Added as pitfall to the refinement skill, Phase 2: for any audit-derived "REST/API exposes sensitive field X" finding, before drafting Done-when:

1. Read the frontend/theme/UI code path that renders the same entity, not just the API registration file the finding cited. If it renders the field unconditionally already, the fix must cover BOTH surfaces (or the finding is fully moot for that field).
2. Grep for an existing app-level classification signal for the SPECIFIC named fields - a redaction/visibility filter class, an authorize-gated projection, a DTO that already omits the field for certain roles. Its presence is a strong, low-effort signal for which named fields are genuinely sensitive vs. which are just co-located in the same registration block by convention. Absence of such a signal is not proof of "fine to leave public," but presence of one for only SOME of the named fields is strong evidence the finding's field list isn't uniformly severe.
3. When the two checks disagree with the original finding's scope (either direction), refine to the verified scope, name the correction explicitly in Technical notes with file:line evidence, and post ONE comment surfacing the correction so a human reviewing the audit disposition understands why the refined ticket differs from the raw finding. This is a "found new information during refinement" note, not a `needs input` gate, when the corrected scope is itself unambiguous and actionable.

## Connections to Existing Knowledge

- Sibling pattern to [[refinement-audit-ticket-mechanism-claim-unverified]] (same audit batch) - that one verifies a finding's *causal mechanism* claim; this one verifies a finding's *severity/classification* claim. Both conclude the same way: a citation-rich audit can be code-accurate at the cited line while still wrong about the surrounding claim, and the fix is a few extra greps/reads, not distrust of the audit as a whole.
- Extends [[refinement-security-audit-batch-follow-up-tasks-pattern]] - that doc establishes "skip Explore, verify cited claims directly," this doc adds that "verifying" means checking sibling code paths (frontend render, cross-app policy class) the finding itself never cited.
- Follow-up from the implementation session: even this refinement's own careful 2-surface verification (theme + REST) missed a third independent consumer of one field, found only by a repo-wide grep for the raw field name during implementation, not by re-reading the files already cited.

## Actionable Takeaways for Jengo

- On any "API leaks field X" finding, always locate and read the corresponding UI render path before writing Done-when - it is frequently a 2-3 minute check (`git grep <field_name> -- theme/` or equivalent) that changes whether the fix is REST-only, frontend-only, or both.
- A named-field list in a security finding is not necessarily uniform in severity - grep for a pre-existing redaction/visibility policy class before assuming every named field needs identical treatment.
- Live-requesting the actual public URL (not just reading source) turns an inference into a confirmed fact - worth the extra step whenever the target site is reachable, especially for a security-tagged ticket where the refined Done-when should cite a concrete reproducible example.
