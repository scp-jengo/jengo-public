# a client SSH approval gate

Elke SSH-verbinding naar een productiemachine triggert
een telefoongoedkeuring via de bestaande JengoWork approvals-inbox (tasks.a client project.com/approvals).
Gebouwd 2026-08-31, JengoWork task 1107 (board 1). Live sinds 2026-08-31 in **monitor**-modus.

## Architectuur (waarom een exe, geen ForceCommand/PowerShell)

`gate.exe` (C#, op de machine gecompileerd met Framework-csc, geen SDK nodig) staat geregistreerd als:

1. **OpenSSH DefaultShell** (`HKLM\SOFTWARE\OpenSSH\DefaultShell`) - sshd start hem voor elke
   shell/exec/subsystem-sessie. Het commando komt binnen via **argv** (`-c "<command>"`).
2. De sftp-subsystem-regel blijft gewoon `Subsystem sftp sftp-server.exe`; Win32-OpenSSH voert
   subsystems OOK via de shell uit, dus de gate ziet `-c "sftp-server.exe"` en start sftp-server.exe
   direct met geerfde handles.

Twee empirisch bewezen Win32-OpenSSH 9.5-valkuilen dwongen dit ontwerp af:

- **ForceCommand + SSH_ORIGINAL_COMMAND is per verbinding stale**: het TWEEDE exec-kanaal op
  dezelfde SSH-verbinding krijgt het commando van het EERSTE kanaal (echo TWO gaf "ONE"), en het
  sftp-kanaal kreeg het vorige exec-commando. Alle multi-exec-tooling (paramiko-deployscripts)
  breekt daarop. Argv via DefaultShell is wel per kanaal correct.
- **Binaire streams door PowerShell's pipeline** worden als tekst gehercodeerd (sftp -> "Garbage
  packet received"). gate.exe start het doelproces met `UseShellExecute=false` ZONDER redirect,
  zodat het kind sshd's ruwe pipes erft.

Dispatch na goedkeuring:
- interactief -> `powershell.exe -NoLogo`
- exec -> `powershell.exe -NoProfile -ExecutionPolicy Bypass -EncodedCommand <b64(cmd)>`
  (zelfde semantiek als de oude DefaultShell=powershell; quoting/exitcodes geverifieerd)
- sftp -> `sftp-server.exe`

## Goedkeuringsflow

1. gate.exe leest een vault-credential met `RequiresApproval=true` met een **scoped read-only
   API key** (alleen dat ene project; de key op de machine kan verder niets).
2. Die read maakt automatisch een access-approval aan -> vault ntfy/WhatsApp + JengoWork-poller
   webpusht binnen 30s naar alle geabonneerde telefoons.
3. Goedkeuren in JengoWork = passkey-ceremonie (WebAuthn actief). Approve geeft een
   **15-minuten-venster** waarin alle verbindingen direct doorgaan (deploy-scripts spammen niet).
4. Deny = 403 = sessie geblokkeerd (ook in monitor-modus). Pending verloopt na 30 min.

## Modi (`C:\ProgramData\ssh-approval-gate\config.json`)

| mode | gedrag |
|------|--------|
| `off` | gate uit, geen vault-call |
| `monitor` | 1 vault-call per verbinding (notificatie), blokkeert alleen bij expliciete deny; pending/vault-down = doorlaten (`ALLOW-MONITOR` in log) |
| `enforce` | wacht op approve (max `timeoutSeconds`, poll `pollSeconds`); deny/timeout = blok; vault onbereikbaar = `failMode` (`closed` = blok, `open` = doorlaten) |

**`bypassUsers`** (sinds 2026-09-05, besluit op task 1107: de approver bypasst zelf): lijst Windows-accountnamen die de gate volledig overslaan voor hun EIGEN logins —
geen vault-call, geen notificatie, wel een `ALLOW-BYPASS`-regel in gate.log. Case-insensitive
match op `Environment.UserName`. NOOIT een gedeeld account (Administrator) opnemen: dat zou
iedereen laten passeren. De approver krijgt hiervoor een eigen Windows-account op de machine.

**Uitrol:** staat op `monitor`. Naar `enforce` pas nadat (a) een echte approve-tap E2E is
geverifieerd en (b) de approver onboarded is. Besluit (2026-09-04): de approver keurt via de
JengoWork approvals-inbox (PIN/e-mailcode-step-up of passkey; vault-feature "per-credential
approvers", task 1181, staat live) en bypasst zijn eigen logins via `bypassUsers`.
Volledige stappen: `ENFORCE-RUNBOOK.md`.

## Noodtoegang (lockout)

- Er is altijd een out-of-band toegangsroute (de gate raakt die niet). Via die route de gate
  uitzetten (`"mode":"off"` in de config, geen sshd-herstart nodig) of de OpenSSH DefaultShell
  terugzetten naar de oorspronkelijke waarde (bewaard in een rollback-bestand op de machine).
- Maak vooraf een backup van `sshd_config` en van de vault-database vóór wijzigingen.
- sshd herstarten vanuit een SSH-sessie sterft met de sessie mee: gebruik een one-shot
  schtask als SYSTEM (`schtasks /Create ... /RU SYSTEM` + `/Run`).

## Bestanden op de machine (`C:\ProgramData\ssh-approval-gate\`, ACL: SYSTEM+Administrators)

- `gate.exe` - actief; `gate.cs` - bron (deze repo is leidend); hercompileren:
  `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /out:gate_new.exe gate.cs /r:System.Web.Extensions.dll`
  en dan rename-swap (gate.exe kan image-locked zijn: eerst `Move-Item gate.exe gate_old.exe`).
- `config.json` - bevat de scoped API key (NIET in git)
- `gate.log` - START/ALLOW/DENY-audittrail per kanaal
- `defaultshell-rollback.txt` - oude DefaultShell-waarde

## Testbattery (gedraaid 2026-08-31, alles groen)

multi-exec op 1 verbinding (ONE/TWO/THREE correct) - quoting (`echo "A B"` -> `A B`) -
exitcode-passthrough (5) - sftp write/read/delete roundtrip - interactieve shell - per-kanaal
correcte gate.log-entries - vault-gedrag - scoped key kan geen ander project lezen.
Nog niet E2E: echte approve-tap (vereist passkey van the owner) en deny-tap.
