---
id: claude-mythos-preview-2026
tags: [mythos]
domain: claude
---
# Claude Mythos Preview — april 2026

Aangekondigd 7 april 2026. Anthropic's meest capabele model ooit, een volledige tier boven Opus 4.7.

## Toegang

- **Niet publiek beschikbaar**
- Alleen via **Project Glasswing**: 12 founding organisations + ~40 vetted critical infrastructure operators
- Prijs voor partners: $25/M input, $125/M output (5× Opus 4.7)
- Beschikbaar op AWS Bedrock (gated) en Google Cloud Vertex AI (Private Preview)

## Waarom niet publiek

Het model is letterlijk te gevaarlijk voor open toegang:
- Op dezelfde testomgeving: **181 werkende Firefox exploits** (Opus 4.6: 2)
- Vond autonoom een 27 jaar oud OpenBSD TCP SACK RCE-lek
- Vond autonoom een 17 jaar oud FreeBSD NFS RCE (CVE-2026-4747)
- Anthropic heeft een **244 pagina's system card** gepubliceerd — eerste keer ooit voor een niet-publiek model

## Benchmarks

- SWE-bench Verified: 93,9%
- SWE-bench Pro: 77,8%
- Terminal-Bench 2.0: 82,0%
- USAMO 2026: 97,6%

## Wanneer publiek beschikbaar?

Geen concrete datum. Een getemperde versie zal uiteindelijk als regulier genummerd model komen (mogelijk Opus 5 o.i.d.), maar dat is maanden tot jaren weg.

## Relevantie

Mythos zit boven de publieke modellen die wij gebruiken (Sonnet 4.6). Opus 4.7 bestaat en is via de API bereikbaar. Mythos is buiten bereik voor normale teams.
