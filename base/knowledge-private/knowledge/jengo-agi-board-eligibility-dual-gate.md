# Jengo-AGI board eligibility: de dubbele filter-gate

**Datum:** 2026-07-18 · **Aanleiding:** "jengo-agi spawnt geen ClickUp workers meer" — bleek correcte filtering door verkeerde config, geen bug.

## Het mentale model

Een ClickUp-taak wordt pas een worker als hij door BEIDE poorten komt, in deze volgorde:

**Poort 1 — ClickUpMonitor (fetch):** pollt uitsluitend projecten uit `project-configuration.json` met `Enabled: true` ÉN een non-lege `MonitoredStatuses`-lijst. Per status een aparte API-call (`statuses[]=todo` etc.). Een board dat enabled is maar lege statuses heeft wordt STIL overgeslagen (log: "enabled but no statuses configured", `LastPolled` blijft 0001-01-01).

**Poort 2 — OrchestrationService (filter):** dropt gefetchte taken waarvan (a) de status niet in de globale `configuration.json statuses[]` staat (case-insensitive) of (b) het list-ID niet in `configuration.json boards[]` staat. Daarna pas assignee-check, cooldown, capacity.

## De drie manieren waarop dit stil misgaat

1. **Dashboard-toggle-val:** de Projects-tab enable-toggle zet alleen `enabled`, nooit `MonitoredStatuses` → board lijkt "Active" maar wordt nooit gepolld. (Zo stonden IAM + Jengo Web weken dood met 23 eligible taken.)
2. **Status-drift:** het refinement-proces zet taken op `refined`, maar als refined niet in MonitoredStatuses + globale statuses[] staat is elke refined taak onzichtbaar. Workflow-statussen en monitor-config moeten synchroon evolueren.
3. **boards[]-vergeten:** board wel in project-config enabled maar niet in `configuration.json boards[]` → wordt gefetcht (als statuses gezet) en daarna alsnog gedropt door poort 2.

## Diagnose-volgorde (5 min)

1. `GET /api/status` → `paused`/`clickUpWorkerEnabled`/`runningAgents`.
2. `GET /api/projects` → per board: `enabled` + `monitoredStatuses` + `lastPolled` (0001-01-01 = nooit gepolld = poort 1 dicht).
3. `configuration.json` op de server → staat het list-ID in `boards[]`, de status in `statuses[]`?
4. Per-taak: assignee gezet? (menselijke assignee = nooit autonoom) · cooldown (24h todo/backlog, 2h review)?
5. `POST /api/scan-now` en kijk of runningAgents springt.

## Veilig repareren

- **Per board:** `PUT /api/projects/{listId}` met het VOLLEDIGE object (behoudt gitHubRepoUrl/localFolderPath/category). Dit is wat de dashboard-inputs doen.
- **Globaal:** `POST /api/configuration` met de bestaande file-inhoud + wijziging (deployed build behoudt project-entries; oudere committed code resette ze — verifieer na de POST met `GET /api/projects`).
- Na config-writes ALTIJD terugverifiëren met GET — velden kunnen stil verdwijnen bij concurrent saves.

Spawn-rate historiek als sanity-check: `agent-*`-logs per dag tellen in `C:\deployed\jengo-agi\logs` (normaal 40-90/dag).
