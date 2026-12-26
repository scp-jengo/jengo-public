---
id: terraab-asml-semiconductor-strategy
type: knowledge
tags: [technology, semiconductors, tesla, elon-musk, asml, ai-hardware, geopolitics]
created: 2026-05-03
source: transcript-auto-integration
confidence: 0.85
---

# Terraab + ASML — Semiconductor Strategy Synthesis

**Source:** Video transcript, ~May 2026. Presenter has 14+ years covering Elon's companies.

---

## The Project: Terraab

Joint venture between **Tesla, SpaceX, XAI** — $25B chip factory.

**Targets:**
- 200 billion custom AI chips per year
- 1 terawatt of compute annually
- 80% of output to orbital AI satellites (SpaceX)
- Two chip types: inference chips (Tesla vehicles + Optimus robots) + D3 chip (orbital AI)
- Initial: 100,000 wafer starts/month → Full scale: 1 million wafer starts/month
- Scope: everything under one roof — design, lithography, fabrication, memory, advanced packaging, testing, mask making

**Scale reference:** TSMC's entire global output = ~1.4M wafer starts/month. Terraab at full scale = 70% of that from one factory.

---

## The Bottleneck: ASML EUV Machines

Every chip at 2nm requires an **EUV (Extreme Ultraviolet) lithography machine** from ASML, headquartered in Veldhoven, Netherlands (pop. 45,000).

### Why EUV is necessary
- At 2nm, features are smaller than a virus — conventional light can't print them
- EUV = 13.5nm wavelength (visible light = 400-700nm — 30-50x shorter)
- At 13.5nm, **everything absorbs the light** — air, glass, water
- Entire optical system must be reflective (no lenses)
- Machine must operate in ultra-high vacuum

### How EUV light is generated (sounds like sci-fi)
1. High-powered laser fires at molten tin droplets 50,000 times/second
2. Each droplet vaporizes into plasma **hotter than the surface of the sun**
3. Plasma emits EUV light
4. Mirrors (picometer flat) collect and focus it onto the silicon wafer

### The Zeiss mirrors
- Made by Zeiss in Oberkochen, Germany
- Polished to **picometer flatness** (1 trillionth of a meter)
- Scaled to Germany's size (900km), tallest bump = <1mm
- Smoothest surfaces ever created by humans
- Each mirror: **18-24 months to fabricate** — physics of polishing, cannot be rushed

### Machine specs
- 180 tons (weight of empty Boeing 747)
- Size of a city bus
- 100,000+ components from 5,100 suppliers across 15 countries
- Cost: $200M - $400M each
- Shipping: 20 trucks + 3 cargo planes; installation = months; calibration = more months
- ASML took from 2001 prototype → 2019 commercial production = **18 years** (after a decade of prior development)

### Global supply situation (2026)
| Year | ASML EUV machines shipped |
|---|---|
| 2024 | 44 |
| 2025 | 48 |
| 2026 (forecast) | 60 |
| 2027 (forecast) | ~70 |

- **~400 total EUV machines exist worldwide**
- Every machine already allocated years in advance (TSMC has ~60% of global EUV capacity)
- TSMC, Samsung, Intel are booked for years — no spare capacity, no second source

### The math problem for Terraab
At 2nm, each chip requires 15-25 EUV layers. Each tool processes ~45,000 wafer starts/month/layer.

| Terraab target | EUV machines needed |
|---|---|
| Initial (100K wafer starts/month) | 30-75 |
| Full scale (1M wafer starts/month) | 300-500 |

**Full scale needs more EUV machines than currently exist on Earth.**

Cost of EUV machines alone at full scale: **>$100 billion** (4-7x the entire announced Terraab budget).

Lead time if ordered today: 18-36 months. ASML's next 2 years already allocated. Terraab might receive ~10 machines by 2029 if lucky.

**Conclusion of naive analysis:** Physically impossible with current supply chain.

---

## Why the Naive Analysis Is Wrong: Two Strategic Plays

### Play 1: Iteration Speed (the mask shop advantage)

**Current chip development cycle (external foundry):**
1. Design chip (days-weeks)
2. Send to TSMC in Taiwan
3. TSMC makes mask/stencil: 2-4 weeks
4. Fabrication run: 2-3 months (50-100+ layers, ~1 day each)
5. Ship test chips back
6. Find bugs, redesign → repeat

**Total: 3-4 months per iteration. Complex chip = 5-15 iterations = 1-3+ years.**

**Terraab chip development cycle (in-house):**
1. Design chip revision (hours-days, with AI assistance)
2. Walk to in-house mask shop → make mask (days, not weeks)
3. Run targeted wafer lots on own tools: days to couple weeks (not months)
4. Find bug → back to step 1

**Total: 1-2 weeks per iteration. 5-10x compression.**

**Key insight:** For prototyping and iteration, Terraab doesn't need 500 EUV machines. It needs **2-5, maybe fewer.** The mask shop is the bottleneck-killer. Without it: waiting weeks for external mask makers. With it: days.

**The compounding advantage:** Each iteration removes transistors that fire but don't contribute to Tesla's specific AI models. After many rapid iterations, Tesla's chip becomes a custom "kitchen" — same transistor count as Nvidia GPU but far higher percentage doing useful work for Tesla's inference workloads. This is Apple's entire silicon strategy — marrying hardware and software.

**Competitive moat:** Figure AI, Boston Dynamics, others will buy Nvidia general-purpose chips off the shelf. They can't iterate weekly, can't remove unused features, can't reshape cache for their specific model architecture. By the time any competitor builds equivalent iteration infrastructure ($2B+ investment + years), Tesla is hundreds of design iterations ahead. **The head start compounds.**

### Play 2: Advanced Packaging / Chiplet Architecture

**Old way (monolithic):** One giant chip trying to cram everything onto one die.
- At 2nm, a large GPU might have 30-40% yield (60-70% goes in the trash)
- Extremely expensive, all-or-nothing

**New way (chiplets):** Multiple small chips, each focused on specific function.
- Compute cores: 2nm (EUV required)
- Memory: 5nm (DUV — much cheaper, widely available)
- I/O: 7nm (DUV — even cheaper)
- Each chiplet yield: ~80% — if one is bad, snap in a new one (Lego-like)

**Advanced packaging** connects chiplets via thousands of microscopic high-bandwidth links — approaching monolithic performance but with much better yield and flexibility.

**EUV impact:** Only compute cores need 2nm EUV. EUV-intensive work = maybe 1/4 of the silicon or less. Rest uses readily available, much cheaper DUV equipment.

**Real-world proof:**
- 2019: AMD switched to chiplet architecture → TSMC manufacturing
- AMD: <5% → >30% server market share
- AMD stock: $30 → $200
- **The packaging architecture was worth more than the transistor technology**
- Nvidia uses same packaging → most valuable company in world (2026)

**Terraab's hybrid model (medium-term):**
1. Outsource 2nm compute chiplets to TSMC/Samsung (who already have EUV machines)
2. Use cheaper external fabs for 5nm memory + 7nm I/O (no EUV needed)
3. Terraab owns: design intelligence + 3D chiplet stacking + high-bandwidth interconnect + integrated testing + rapid iteration via in-house mask shop

**Result:** ASML-intensive volume work shared with external foundries. Terraab owns the design-to-packaging loop at a speed no competitor can match.

---

## Advantages for Optimus (Tesla robots)

Three metrics where custom silicon compoundsover time:

1. **Power efficiency:** Every watt burned = minutes less runtime. 50% more efficient chip = dramatically longer runtime per charge. Iteration removes wasted transistors each cycle.

2. **Latency:** Milliseconds matter for robot safety and fluid motion. Iterating shortens critical data pathways on chip. Fluidity vs. jerky motion difference.

3. **Throughput:** More computation per chip → fewer chips per robot → lower cost per unit. Path to $2/hour robotic labor cost (vs. $40T/year global human labor market). This changes everything about manufacturing.

---

## Geopolitical Dimension

**Taiwan risk:** TSMC hosts ~60% of world's advanced chip capacity. If China takes Taiwan:
- China will redirect capacity to itself, away from US
- US currently bars China from TSMC's advanced nodes — that policy ends immediately upon Chinese takeover
- This makes US domestic advanced chip capacity not just economically valuable but **strategically existential**

**China's EUV effort:**
- National Manhattan Project for EUV, led by Huawei
- Completed working EUV prototype early 2025
- Prototype: 100 watts EUV power vs. 600+ watts needed for production = 6x gap
- Best Chinese chips match ASML's **2008-era** technology (17 years behind)
- Realistic Chinese EUV volume production: 2030-2035 (optimistic)
- China will eventually build one — question is whether fast enough to matter for current AI race, or they just take Taiwan

---

## Emerging Alternatives

**Lace Lithography** — new company announced by Steve Jurvetson (early Elon investor):
- Claims technology enabling transistors **100x smaller** than current EUV allows
- If successful: opens possibility of going beyond the ASML bottleneck entirely
- Unknown timeline, pre-commercial

---

## Strategic Synthesis

**Terraab is NOT a TSMC competitor.** It's a:
1. **Design iteration factory** — in-house mask shop → weekly iteration vs. annual
2. **Advanced packaging factory** — 3D chiplet stacking, high-bandwidth interconnect
3. **Long-term volume fab** — eventually, but not the near-term strategic value

**The Apple analogy:** Apple doesn't manufacture chips — TSMC does. What Apple does: design the chips + control packaging architecture. Result: 30-40% better power efficiency than Qualcomm even though both use TSMC fabs. Tesla = Apple playbook but with weekly iteration instead of annual.

**The SpaceX analogy:** Everyone said lithography is more complex than rocket science. SpaceX was told the same about rockets. They built everything in-house anyway. Whether chips follow the same path is unknown, but the precedent is real.

**Key question:** Does Terraab need 500 EUV machines? Maybe not, if:
- Rapid iteration (2-5 machines) drives chip optimization far enough
- Chiplet architecture reduces EUV exposure to 25% of silicon
- External foundries handle EUV-intensive volume
- New lithography technologies (Lace etc.) eventually supersede ASML

**The real bottleneck summary:** One Dutch city of 45,000 people controls the single most critical bottleneck in the entire technology industry. The AI revolution — every robot, self-driving car, orbital AI satellite — ultimately traces back to tin droplets vaporized by lasers, reflected off mirrors smoother than anything in nature, assembled in Veldhoven.
