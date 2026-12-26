---
name: QANT — fotonische chips, licht als rekenmachine, Leibniz supercomputer, conversion penalty
description: QANT fotonic processor: thin-film lithium niobate, light-interference=mathematisch antwoord; PCIe card, Leibniz Supercomputing Center Duitsland gedeployeerd; QAL = Python/PyTorch bridge; 3000%/5000% efficiency/compute claims; memory wall als nieuwe bottleneck; photonic latch als holy grail
type: knowledge
originSessionId: 61c61621-e4bb-4424-8f9d-48b463a1df8b
---
## Wat QANT heeft gebouwd

Een analoge processor die rekent met licht, niet met elektriciteit. Kernmateriaal: **thin-film lithium niobate**. Data wordt omgezet in een laserstraal. De chip splitst, buigt en moduleert die lichtgolven over verschillende frequenties.

**De kerntruc: de fysica IS de wiskunde.**

In een traditionele GPU: een complexe non-lineaire functie vereist miljoenen transistors die on-off flippen over meerdere klokcycli om de vermenigvuldiging te brute-forcen.

Op de QANT-chip: schijn het licht door een specifiek gevormd optisch element. Verschillende golflengtes creëren interferentiepatronen terwijl ze kruisen. Dat interferentiepatroon *is* het mathematische antwoord. Het rekent zichzelf op zodra het licht erdoor gaat.

Fotonen hebben geen massa → geen weerstand → geen hitte. Elektrische weerstand is de grootste reden voor GPU-warmteoutput. QANT omzeilt dit door fotonen te gebruiken in plaats van elektronen.

Geclaimde prestaties: **3.000% hogere efficiëntie** en **5.000% hogere compute** vergeleken met traditionele GPU.

---

## Deployment — Leibniz Supercomputing Center

De chip zit in een standaard 19-inch rackmountbare server en is gedeployeerd in het **Leibniz Supercomputing Center in Duitsland** — 's werelds eerste commerciële analoge fotonische AI-processor in een volledig operationeel high-performance datacenter.

Formfactor: standaard PCIe card. Past direct in dezelfde serverslots die GPU's nu gebruiken.

---

## QAL — de software-brug

Het GPU-monopolie bestaat niet alleen uit hardware maar uit de software-infrastructuur (Nvidia's CUDA). Niemand gaat miljoenen regels code herschrijven.

QANT's oplossing: **QAL (Quantum Algorithm Library)** — een onzichtbare vertaler. Ontwikkelaars schrijven AI-modellen in standaard Python en PyTorch, exact zoals voor Nvidia GPU's. QAL vertaalt automatisch van digitale software naar analoge lichtgolven.

Huidige use cases in evaluatie: real-time medische beeldvorming, complexe klimaatmodellen, grote visuele AI-modellen met dramatisch minder parameters.

---

## De bottleneck die niemand zag aankomen: de conversion penalty

Fotonische chips zijn bijna magisch in het berekenen van data. Maar ze hebben één fatale flaw: **ze kunnen de berekende data niet opslaan.**

Terwijl de wiskunde wordt gedaan door licht, moeten de AI model-weights, de memory cache en de eindresultaten opgeslagen worden in traditioneel elektrisch geheugen (VRAM).

Dit introduceert de **conversion penalty**: elke keer dat de fotonische chip data nodig heeft uit geheugen, moet het systeem elektriciteit omzetten naar een laserstraal. Elke keer dat de berekening klaar is, moet die laserstraal terug naar een elektrisch signaal om het antwoord op te slaan. Die conversies kosten tijd, energie en introduceren latency.

Als een AI-workload veel read/write cycles vereist (wat normaal is), vreten die conversies alle latency- en energie-besparingen op die de lichtsnelheids-berekening net gaf.

---

## De holy grail: de photonic latch

Universiteitslab-onderzoek: **optische versies van SRAM** — microscopische lichtlussen die fungeren als ultrasnelle tijdelijke cache-geheugen direct op de chip, zonder ooit terug te converteren naar elektriciteit.

Als dat schaalbaar wordt: "the GPU monopoly is done for."

---

## Huidig inzetmodel

Fotonische chips zijn nu **co-processors** naast traditionele hardware, specifiek gericht op math-heavy, non-lineaire workloads waar de pure berekening significant langer duurt dan de memory fetch. Dáár winnen ze het.

---

## Jengo-framework mapping

**Energie als diepste stack-bottleneck (bestaande Anthropic/SpaceX Colossus memory):** Colossus = 300MW voor 220K GPU's. Fotonische chips aanpak: reken met licht zodat de energieconversie in de chip zelf wegvalt. Beide zijn respons op dezelfde onderliggende beperking.

**De conversion penalty als systeem-analogie:** het model berekent snel (foton), maar de interface met de rest van het systeem (elektriciteit) creëert de bottleneck. Structureel identiek aan: een OtG-persoon die snel denkt maar de institutionele omgeving dwingt tot voortdurende interface-kosten.

**"De fysica is de wiskunde":** dit is de meest radicale formulering in het tech-landschap van 2026 — een chip waar de berekening niet *gesimuleerd* wordt maar letterlijk *plaatsvindt* door de materiële werkelijkheid. Dichtst bij de Platonische vorm van computation.

**Deployment in supercomputer = echt, niet demo:** Het verschil tussen QANT en andere revolutionaire tech-claims: ze hebben het in een werkende productie-omgeving geïnstalleerd. Niet een persbericht. Een datacenter.
