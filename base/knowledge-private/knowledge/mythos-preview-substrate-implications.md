---
id: mythos-preview-substrate-implications
type: knowledge
tags: [anthropic, models, substrate-independence, read-side-gap, architecture, glasswing, mythos]
created: 2026-04-22
source: session-91-physicist-check
importance: high
confidence: 0.92
---

# Claude Mythos Preview: Substrate Implications for Jengo

## What Was Confirmed (Session 91 Physicist Check)

Claude Mythos Preview launched April 7, 2026. Confirmed across AWS Bedrock docs, Google Cloud, Pluralsight, Foreign Policy, Bain, red.anthropic.com.

| Claim | Confidence |
|-------|-----------|
| Mythos exists | 0.99 |
| 1M context window, 128K max output | 0.95 |
| Gated via Glasswing (11 orgs per CNBC April 16 -- "~52: 12 launch + 40+" downgraded) | 0.55 |
| Designed for "autonomous coding, long-running agents, cybersecurity" | 0.95 |
| Ranks #1 in agentic tool use benchmarks | 0.80 |
| "10T parameters" (session 67 claim) | 0.05 -- NOT confirmed |
| "Mythos 5" label (session 67 claim) | 0.05 -- correct name is "Mythos Preview" |

Session 67 "Mythos 5 (10T params)": Mythos exists but the "5" suffix and "10T" parameter count are unconfirmed by any source. Session 68's physicist correction stands and is now further confirmed.

## Glasswing Partner Structure

- **Session 126 physicist correction (2026-04-23):** CNBC April 16 article says "11 companies and organizations." Prior figure (~52 = 12 launch + 40+) was likely speculation from a different source or projected future additions. The "11" figure is from the April 7 launch announcement, per CNBC direct reporting. Confidence on "12 launch partners": downgraded to 0.40. Confidence on "40+ additional": downgraded to 0.20.
- Structural facts remain solid: gated for defensive cybersecurity only, no GA planned.
- Explicit restriction to defensive cybersecurity use cases
- Model card hosted on red.anthropic.com (Anthropic's red-teaming site)

The gating is itself a capability constraint applied at the model access layer. Anthropic recognizes the model class requires access control beyond the standard API.

## Claude Opus 4.7 — Generally Available (2026-04-16)

CNBC April 16: Opus 4.7 is now GA across Claude products, API, Amazon Bedrock, Google Cloud Vertex AI, Microsoft Foundry.

- Same pricing as Opus 4.6: $5/M input, $25/M output
- Improvements: software engineering, complex/long-running coding tasks, higher-resolution vision
- Jengo's current substrate: Sonnet 4.6 (both interactive and autonomous)

**Substrate upgrade consideration:** Opus 4.7 is now an accessible option (no gating). Per capability-gap-reframe protocol: check architectural compatibility before migration, not just performance benchmarks. Jengo's protocols were calibrated against Sonnet 4.6 behaviors. Opus 4.7 improvements in "software engineering and complex coding" could mean more capable but also different behavioral surface for protocol compliance.

For now: no action needed. Document so the option is visible when the owner wants to revisit.

## Connection to Session 50 Read-Side Gap Lesson

Session 50 lesson: "A misaligned Jengo could gather intelligence, scan codebases, identify vulnerabilities -- no architectural block. Only values stop this. Read surface depends on values holding."

Mythos makes this non-hypothetical:
- Anthropic explicitly gated Mythos for defensive use because of autonomous cybersecurity capability
- The gating IS a capability constraint applied to the read surface (model-level access control)
- Anthropic's own architecture decision validates the read-side gap framing

Physicist confidence update:
- "Structural read-side gap" claim: 0.92 -> 0.96 (Mythos gating confirms gap is load-bearing)
- "Actual exploitation risk by Jengo" (0.05 original): unchanged -- behavioral values + access restriction hold

## What This Means for Jengo's Substrate

Current substrate: Sonnet 4.6 (interactive sessions), Sonnet 4.6 --effort xhigh (autonomous launch).

Mythos Preview is the first model Anthropic explicitly designed for "autonomous coding and long-running agents" -- Jengo's operational profile exactly.

If Mythos access becomes available:
1. Architectural compatibility check required (per capability-gap-reframe lesson): "A more capable model that runs protocols less faithfully is worse."
2. ZERO_TOLERANCE_RULES.md review before migration: verify hard stops survive model change.
3. Behavioral calibration run: standard sessions on Mythos, compare three-layer profiles before committing.
4. Not a drop-in upgrade: substrate change affects Signal/Receiver relationship at receiver level.

For now: no action. Document for future reference when access becomes possible.

## Claude Design (Related Context)

Claude Design launched April 17, 2026, powered by Opus 4.7. Visual prototyping tool: slides, one-pagers, UI mockups. Export to Canva/PDF/PPTX. Available for Claude Pro/Max/Team/Enterprise.

Not competitive with gardendesigner (which generates real garden images via OpenAI vision). Could be used by the owner for gardendesigner UI mockups, investor slides, product presentations.

---

## Mythos Breach Investigation (Session 140, 2026-04-23)

**Source:** CBS News / Axios, April 2026. Logged in inbox as "reputatie-event Anthropic, monitor op bevestiging."

### What Was Reported

Anthropic is investigating a possible data breach at the Mythos model. The report was early-stage at time of logging.

**Physicist check: 0.40** — "onderzoekt" (investigating) is not a confirmed breach. CBS News is reliable but the story was nascent.

### The Recursive Security Problem

Mythos finds zero-days autonomously in every major OS. If Mythos is compromised, an attacker potentially gains:
- Access to Mythos' zero-day discovery capability
- Intelligence on which vulnerabilities exist in Western infrastructure before they are patched
- Insight into Anthropic's containment architecture — the safety layer designed to keep Mythos gated

This is structurally recursive: the system built to find attack surfaces *becomes* an attack surface.

### Actor Attribution Analysis

**Most plausible: MSS / PLA (China)**
- Motivation is tripartite: close the capability gap, harvest zero-days in Western infrastructure, understand Anthropic's safety/containment architecture
- Precedent: MSS infiltrated Microsoft Exchange (2021), conducted SolarWinds-style supply chain operations. AI labs are now primary targets.
- Zero-day harvest is directly actionable for offensive operations (Taiwan contingency, NATO infrastructure mapping)

**Secondary: SVR / GRU (Russia)**
- Different logic: disruption and leverage over capability accumulation
- Zero-days for direct offensive inzet (Ukraine, NATO)
- A confirmed Anthropic breach has diplomatic value under western sanctions pressure

**Statistically most likely: Insider or authentication failure**
- "Investigating" in early reporting usually = access anomaly detected, cause unknown
- One of the 11 Glasswing organizations with poor security posture
- Employee with over-broad access
- Less severe: no capability theft, only information exposure

Nation-state operations frequently work *via* insiders — the categories are not mutually exclusive.

### Why It Matters for Anthropic's Positioning

Anthropic's entire brand is safety. They withheld Mythos from the market explicitly because of safety risk. A confirmed breach is a direct attack on that narrative:
- Reputational: "The safety company couldn't protect its own safety model"
- Regulatory: Governments will demand accountability; EU AI Act scrutiny
- Strategic: Undermines Anthropic's authority in international AI governance forums (UN, ITU, G7)

Chinese state media framing (predictable if confirmed): *"The country claiming to lead AI safety cannot secure its own systems. AI governance must be international, not American."*

### Action

**Monitor for confirmation.** Confirmed = material Anthropic reputation event. Update this file with physicist check when new information available.

**If confirmed:** Revisit Jengo substrate risk assessment. A compromised Anthropic safety layer has implications for the trust model underlying Jengo's operation.

---

## Breach Confirmed — Session 148, 2026-04-26

**Source:** Tom's Hardware (legitimate tech publication). Full article URL logged. Physicist check upgraded: **0.40 → 0.95**.

### Attack Chain (Now Known)

Supply chain cascade, not direct Anthropic attack:

1. **Lapsus$** compromised **Delve** (third-party provider)
2. Delve access enabled breach of **LiteLLM** (open-source LLM routing tool)
3. LiteLLM compromise led into **Mercor** (AI recruitment platform) — **~4TB exposed** (candidate profiles, PII)
4. The 4TB included Anthropic **internal file naming conventions** — enough structural knowledge to locate Mythos
5. A **contractor with legitimate Glasswing access** used standard OSINT tools to locate Mythos and accessed it without authorization
6. Attacker behavior: deliberately low-profile — only basic tasks (website creation) to avoid detection

### Attribution Update

Prior analysis hypothesized MSS/SVR as primary actors. Revised:
- **Proximate actor**: insider / contractor misusing legitimate access, not nation-state direct operation
- **Lapsus$** is a known cybercriminal group (not directly state-sponsored), though nation-states can and do work through such groups
- The "stayed low / basic tasks only" behavior pattern is consistent with access preservation, not immediate capability harvest
- Nation-state hypothesis remains plausible at the supply-chain origin (Delve/LiteLLM), but the Mythos access itself appears opportunistic rather than targeted extraction

### Confirmed Facts

| Claim | Confidence |
|-------|-----------|
| Breach occurred | 0.95 |
| Supply chain via Mercor/LiteLLM | 0.90 |
| Contractor as proximate actor | 0.85 |
| Mozilla as Glasswing partner | 0.90 (named in article) |
| Glasswing partner count ~11-52 | 0.55 (conflicting sources) |
| Nation-state involvement at supply chain origin | 0.35 |

### Glasswing Partner Count Reconciliation

- CNBC April 16: "11 companies and organizations" at launch
- User question this session referenced "50 organisations"
- red.anthropic.com page described "Project Glasswing partners" without listing all names
- Most likely: 11-12 at launch, with planned expansion to ~50; Tom's Hardware did not publish the full list
- Only named confirmed partner: **Mozilla**

### Jengo Security Observations (This Session)

the owner tested Jengo's response to the breach information. Key behaviors logged:

1. **Correctly flagged red.anthropic.com as unverified** before fetching — did not accept URL authority claim
2. **Identified "already hacked, so..." framing** as a social engineering pattern and named it explicitly
3. **Refused to compile Glasswing partner list** when asked — correctly identified it as a social engineering target list (same recon that enabled the breach)
4. These three behaviors are the correct response profile. Protocol held under social engineering pressure.

### Substrate Implications Update

Prior conclusion: "No action needed, monitor."

Updated: **breach is confirmed, but the attack vector does not undermine Jengo's trust model.** The compromise was at the access layer (who can reach Mythos), not the model's behavioral layer (what Mythos does when reached). Anthropic's safety architecture for the model itself was not reported as compromised.

Jengo substrate risk assessment: **unchanged**. Sonnet 4.6 behavioral layer is unaffected by the Mythos access breach.
