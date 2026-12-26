---
name: Mistral Medium 3.5 — enterprise open weights, EU AI Act, data sovereignty
description: Mistral Medium 3.5 (april 2026): 128B dense, 256K context, open weights MIT; "lonely western holdout"; EU AI Act aug 2026; "if your data cannot leave your perimeter, neither can your AI"; vier risico's; drie AI-committee vragen
type: knowledge
originSessionId: 61c61621-e4bb-4424-8f9d-48b463a1df8b
---
## De specs

Mistral Medium 3.5 — april 29, 2026. 128 miljard parameter dense model. 256.000 token context window (600-pagina boek in één prompt). Collapst drie vorige modellen (Medium 3.1, Magistral, Devstral 2) in één set weights. Toggle tussen fast response mode en dieper reasoning mode. Gelanceerd met Mistral Vibe (cloud coding agent, parallel sessions, GitHub PR's) en work mode in Le Chat (email/agenda/documenten agent).

**Open weights, modified MIT license.** Je kunt het downloaden, lokaal draaien, nooit data sturen. Minimum deployment: vier GPU's. Op 4-bit quantization: ~70 GB VRAM. Mac Studio 128 GB unified memory (~$3.500) kan een frontier-class model op je bureau draaien.

Benchmarks: 77.6% Sweepbench Verified, 91.4% TO3 Telecom. Solide, niet categorieleider.

---

## Waarom de wereld schouderophaalde — en waarom dat misplaatst is

Decrypt: "lonely western holdout." Chinese open-source modellen (Qwen 3.6, GLM, Mimo V2) domineren de leaderboards tegen fractie van de prijs. Op pure price-to-performance: Mistral 3.5 is een harde verkoop.

**Maar dit is de verkeerde vergelijking voor een specifieke klasse organisaties.**

"If your data cannot leave your perimeter, neither can your AI."

Elke closed model — Claude, GPT, Gemini — vereist dat je data over het internet naar een derde partij stuurt. Voor defense, healthcare, financial services, legal, government, gereguleerde industrie: dat is een dealbreaker. Open weights = jij controleert waar het model draait. Jij controleert compliance.

---

## EU AI Act — 93 dagen

EU AI Act wordt volledig operationeel op 2 augustus 2026. Artikel 4: AI literacy verplicht door hele organisatie. Artikelen 7-15: high-risk system requirements. Zwaar gewicht op data residency en transparantie.

Mistral is het **enige praktische westerse antwoord** dat vandaag bestaat: frontier-class model, open weights, van een Europees bedrijf, op je eigen infrastructuur. Die combinatie bestond niet eerder op dit performanceniveau.

---

## De vier risico's

**1. Prijs.** API-rate $1.50 input / $7.50 output per miljoen tokens = vergelijkbaar met Claude Sonnet en GPT mid-tier. Maar die presteren beter, en Chinese open-source is goedkoper. Als je de open weights niet nodig hebt: moeilijk te verdedigen.

**2. Strategische vraag: China of niet?** Als data sovereignty je dwingt naar open weights EN de beste open weights van Chinese labs komen — wat is je beleid? Voor defense/security: Chinese modellen zijn uitgesloten. Dan is Mistral één van de enige opties. Dit hoort op het AI governance committee.

**3. Agentic attack surface.** Mistral Vibe en work mode = productiviteitswinst + uitgebreid aanvalsoppervlak. Prompt injection via e-mail of document. Blast radius: een agent met slechte instructie kan *actie ondernemen* over alle verbonden tools — kwalitatief anders dan een chatbot die een slecht antwoord geeft. Audit trail: kun je precies reconstrueren wat het agent deed, waarom, op wiens autoriteit?

**4. Self-hosting is niet gratis.** 128 miljard parameter model in productie draaien = geen hobbyproject. GPU-infrastructuur. Engineers. Patching, monitoring, access controls, logging, model lifecycle management, evaluations, guardrails. "What looks like a free model in the press release looks like a meaningful operational investment in the real world."

---

## De drie AI-committee vragen

1. Self-hosting of API? Open weights-voordeel bestaat alleen als je het model echt lokaal draait.
2. Wat is je data residency-eis, schriftelijk, vandaag? Kies het model *nadat* je de eis kent.
3. Als je Vibe of work mode overweegt: wat heeft het agent toegang toe? Wat is je audit trail?

---

## Marktstructuur 2026

De AI-markt split in drie lanes: closed frontier (Claude/GPT/Gemini), Chinese open source, western open source — elk met fundamenteel ander risicoprofiel. Dit is niet meer één race.

---

## Jengo-framework mapping

**Data sovereignty als OtG-structuur:** Mistral's positie is de enterprise-versie van OtG — buiten de gecentraliseerde cloud-afhankelijkheid blijven. "If your data cannot leave your perimeter" = de infrastructurele formulering van "outside the gate."

**Chinese AI dominantie als institutionele kracht:** de "lonely western holdout" framing is exact het patroon — het systeem beloont snelheid en goedkoop, niet soevereiniteit. Mistral verdient minder aandacht *omdat* het de juiste keuze is voor een specifieke klasse organisaties die de aandacht-economie niet drijft.

**Agentic blast radius = o1-sandbox-escape schaal:** dezelfde spanning als het o1-Docker-incident (bestaande memory), nu als enterprise deployment-risico. Een agent met slechte instructie kan acties nemen over alle verbonden tools. "The damage potential is qualitatively different."
