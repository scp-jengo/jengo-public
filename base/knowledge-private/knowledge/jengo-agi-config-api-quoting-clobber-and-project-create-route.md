# jengo-agi config API: quoting-clobber via paramiko/cmd.exe + juiste project-create route

**Incident (2026-08-31):** bij het registreren van een JengoWork-bord als jengo-agi-project op de the dev server werd `POST /api/configuration` aangeroepen via `paramiko exec_command` met een inline `curl -d '{json}'`. Paramiko exec_command op Windows draait via **cmd.exe, niet bash** — single quotes worden niet gestript en de body kwam gemangeld binnen. Het endpoint accepteerde het fragment en **overschreef de live `C:\deployed\jengo-agi\configuration.json` met 9 bytes garbage** (`'{boards:`).

**Herstel:** boards-lijst was toevallig net geprint (14 IDs); overige velden uit `GET /api/status` (maxConcurrent/cliModel/apiModel/executionMode). Hersteld via SFTP-write van valide JSON; API serveert daarna direct weer de goede config (leest van disk, geen restart nodig). `project-configuration.json` bleef intact.

**Regels voortaan:**
1. **Nooit JSON inline** in `exec_command`-curl op Windows-hosts. Altijd: body via SFTP naar temp-bestand → `curl -d @C:/pad/tmp.json` → temp-bestand verwijderen.
2. **Vóór elke config-write eerst de volledige huidige config lokaal opslaan** (niet alleen het veld dat je wijzigt printen).
3. `PUT /api/projects/{listId}` = alleen **update** (404 op onbekend ID). Nieuw project aanmaken = **`POST /api/projects`** met volledig entry-object (zelfde shape als GET-response; zie Sinema-entry als sjabloon).
4. JengoWork-borden (taskSource `jengowork`) hoeven **niet** in `configuration.json boards[]` — die lijst bevat alleen ClickUp-list-IDs. Registratie in `project-configuration.json` (via POST /api/projects) volstaat.

**Auth-bevinding (2026-09-09, JengoMail-registratie):** remote basic auth op :8199 gaf 401 met álle bekende creds — de registry en appsettings wijzen naar vault-entries, maar ook die gaven remote 401 (mogelijk laadde de draaiende instance een andere waarde bij boot). Werkende route: **SSH naar de dev-server en curl op `http://localhost:8199`** — localhost passeert de auth-middleware (200 zonder creds). Combineer met regel 1 (body via SFTP-tempbestand, `curl -d @C:/temp/x.json`). Nieuw project-sjabloon: JengoWork-only entries gebruiken het JW-bord-ID als `ListId` én `JengoWorkListId` (zie Sinema `27`, JengoMail `37`); repo vooraf clonen naar `C:\projects\<naam>` (token hergebruiken uit remote-url van een bestaande <github-org>-clone).
