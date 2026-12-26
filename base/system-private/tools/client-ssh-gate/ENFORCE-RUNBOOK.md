# SSH approval gate: enforce-runbook (task 1107)

Doel: van monitor- naar enforce-modus, met de klant-eigenaar als approver via de JengoWork
approvals-inbox en bypass voor diens eigen logins. Besluit (task 1107, 2026-09-04): de approver bypasst zelf, of keurt goed via de task manager
wanneer iemand anders toegang vraagt.

De doelmachine is een klant-productiehost. Elke stap hieronder die de machine
raakt gaat via RDP of via een approval-gated SSH-sessie (de monitor-gate meldt en laat door).
Noodroute blijft: RDP -> `"mode":"off"` in het gate-configbestand op de machine.

## Wat er al staat (niets hiervan opnieuw bouwen)

- Gate live in monitor-modus sinds 2026-08-31 (vault-credential met scoped key).
- Vault: per-credential approvers (task 1181) + PIN/e-mailcode step-up decide + WebAuthn: LIVE
  (prod-build 2026-09-05 bevat dit).
- JengoWork inbox: webpush + passkey-relay + PIN/e-mailcode step-up
  in de live bundle.
- gate.cs heeft nu `bypassUsers`-ondersteuning (deze PR); de gate.exe OP DE MACHINE is nog de
  oude build en moet éénmalig herbouwd worden (stap 3).

## Stap 1 — JengoWork-onboarding approver

1. JengoWork-account voor de approver met IAM-login en `admin`-rol (de approvals-inbox eist
   role `admin`; gebruik de bestaande "Add Team Member"-flow).
2. De approver installeert de PWA op zijn telefoon en zet
   push aan op de /approvals-pagina.

## Stap 2 — de approver als approver op de gate-credential (vault, global admin)

1. Controleer/maak het vault-account van de approver (e-mailadres
   moet gelijk zijn aan zijn JengoWork/IAM-e-mail, de step-up relay resolvet op e-mail).
2. Als global admin (web-UI of API): haal de huidige approver-lijst op en vervang
   die daarna met de bestaande ids plus de nieuwe approver.
   LET OP: de update vervangt de HELE lijst, bestaande ids meesturen.
3. De approver zet zelf zijn approval-PIN (vault-UI, vereist zijn wachtwoord) of
   registreert een passkey. Zonder eigen PIN/passkey kan hij niet beslissen (agent-proof by design).
4. Test: iemand anders SSH't naar de machine -> push op de telefoon van de approver -> approve met PIN ->
   in monitor-modus zie je `ALLOW approved` in gate.log binnen het 15-min-venster.

## Stap 3 — nieuwe gate.exe + bypass voor de approver (op de machine)

1. Eigen Windows-account voor de approver op de machine (geen gedeeld Administrator-gebruik voor SSH;
   bypass op een gedeeld account = iedereen bypass). Sterk wachtwoord/SSH-key, vault-entry maken.
2. Kopieer de nieuwe `gate.cs` (deze repo is leidend) naar de gate-map op de machine.
3. Herbouw en swap (gate.exe kan image-locked zijn):
   ```
   csc.exe /nologo /out:gate_new.exe gate.cs /r:System.Web.Extensions.dll
   Move-Item gate.exe gate_old.exe; Move-Item gate_new.exe gate.exe
   ```
4. `config.json`: `"bypassUsers": ["<approver-account>"]` toevoegen (verder niets wijzigen).
5. Verifieer: SSH als de approver -> direct binnen, `ALLOW-BYPASS` in gate.log, GEEN nieuw
   approval-request in de inbox; SSH als ander account -> gedraagt zich als voorheen.

## Stap 4 — E2E approve-tap verifiëren (verplicht vóór enforce)

Minimaal één echte approve én één echte deny via de JengoWork-inbox (de approver of the owner, telefoon,
PIN/passkey), zichtbaar in gate.log als `ALLOW approved` resp. `DENY`. Dit is de check die op
2026-08-31 nog openstond.

## Stap 5 — enforce aanzetten

1. `config.json`: `"mode": "enforce"` (laat `failMode` op `closed`; RDP blijft de noodroute).
   Geen sshd-herstart nodig, de gate leest config per verbinding.
2. Direct testen vanaf een niet-bypass account: pending -> melding "[ssh-gate] Goedkeuring
   vereist" -> approve -> sessie opent; daarna een deny-test -> blok.
3. Deploy-scripts/agents die de machine over SSH raken werken binnen het 15-min-venster na één
   approve; buiten dat venster wachten ze max `timeoutSeconds` op een tap.

## Rollback

- `"mode":"monitor"` of `"mode":"off"` in config.json (per direct effectief), of
- DefaultShell terug naar powershell.exe, of
- `gate_old.exe` terug-swappen.

## Openstaand na deze runbook

- Overweeg aparte bypass-audit-alerting (ALLOW-BYPASS-regels dagelijks naar heartbeat/ntfy),
  nice-to-have, niet blokkerend.
