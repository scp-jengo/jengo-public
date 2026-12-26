---
name: seo-god-citabilityscore-and-shareimage-generator-do-not-exist-3373
description: JengoWork board-5 (SEO God) task 3373 named "CitabilityScore" and a "share-image generator" as things to wire into/reuse; neither exists in the codebase - grep before trusting a ticket's own framing of what's already built
metadata:
  type: project
---

Verified 2026-09-13 while refining JengoWork task 3373 (og:image/twitter:image quality check).

**What the ticket claimed vs. what's actually in `seo-god/backend`:**
- "score impact wired into CitabilityScore social-preview dimension" - grepped the whole repo
  (`grep -rli citability`), zero hits. No such model, field, or scoring dimension exists anywhere.
  The closest real analog is `CompositeScan.TechScore`, computed by the fully hardcoded
  `CompositeGeoScoreCalculator.ComputeTechScore(structuredDataCoveragePercent, blockedAiBotCount)`
  - there is no generic "any audit issue feeds a score" hook to plug into. This is the same gap
  already documented for AI-visibility dimensions generally in
  [[seo-god-audit-checker-architecture-embedding-infra-3374]] ("Scores are hardcoded named
  `double?` properties ... not a `Dictionary<string,double>` a new dimension can be appended
  to") - CitabilityScore is a concrete instance of that same pattern, just a name that sounds
  plausible enough to read as "surely this already exists."
- "offers the SEO God share-image generator (1200x630, brand colours + page title)" - also zero
  hits repo-wide for anything image-generation-shaped (no "sharegen", no "1200x630" literal
  anywhere). This would be new work: `SixLabors.ImageSharp.Drawing` for text/shape rendering
  plus a brand-colour/font source, not a call to an existing tool.
- The rest of the ticket's own citations DID check out: task 746 ("Meta Tag Conflict Detector")
  is real (status `planned`, not yet built, but the ticket's description of its scope is
  accurate) and task 1099's bounded-live-fetch + `ImageSharp.Image.IdentifyAsync` dimension-check
  pattern is real and directly reusable for the og:image/twitter:image dimension checks this
  ticket asks for.

**Why this matters:** a partially-accurate, specific-sounding ticket is more dangerous than an
obviously vague one - the concrete threshold numbers (1200x630, 1.8-2.0 aspect ratio, 5MB) read
as evidence the whole spec was written by someone who'd already checked the codebase, which
makes it easy to skip verifying the two invented-sounding proper nouns. Board 5 tickets are
sometimes agent-authored (see [[seo-god-visibility-agent-run-tickets-3352-3353-reuse-websearch-stack]]
for the sibling finding that an agent-authored ticket's claimed stack needs its own verification
pass) - this is the same failure mode surfacing via named-model hallucination rather than
named-tool hallucination.

## Implications for Jengo

Before refining ANY SEO God ticket that names a specific score/model/service by name (not just
"a score" or "an image tool" generically), grep the backend for that exact name before writing
it into Done-when as if it's a known integration point. If it doesn't exist, say so explicitly in
Technical notes and adjust Done-when to something checkable ("wire into whichever composite score
mechanism exists at build time") rather than baking in a name that will send the implementer
looking for something that was never there.

## Connections to Existing Knowledge

- [[seo-god-audit-checker-architecture-embedding-infra-3374]] - the general "no generic
  dimensions list" gap this ticket's CitabilityScore ask is one specific instance of.
- [[seo-god-audit-checker-live-image-dimension-validation-pattern-1099]] - the real, reusable
  bounded-live-fetch + ImageSharp dimension-check pattern this ticket's checker should follow.
- [[seo-god-visibility-agent-run-tickets-3352-3353-reuse-websearch-stack]] - sibling finding that
  board-5 tickets can reference a stack/infra that doesn't actually exist and need independent
  verification rather than trusting the ticket's own framing.
