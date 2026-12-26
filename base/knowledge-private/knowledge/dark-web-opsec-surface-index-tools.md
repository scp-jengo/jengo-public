# Dark Web OPSEC — Surface Index Tools

**Source:** YouTube analysis "Bite Me Explained", integrated 2026-06-18
**Connects to:** a client Insights platform security, IAM server, production server OPSEC

---

## Tools — Signal / Noise cut

### Reëel en serieus

| Tool | Wat het doet | Status |
|------|-------------|--------|
| **Shodan** | Zoekt internet-verbonden devices — IoT, industriële systemen, servers | Legaal, actief |
| **Censys** | Scant continu volledig IPv4 address space via SSL-certs + open ports | Legaal, University of Michigan |
| **IntelX (Intelligence X)** | Searchable archive van geleakte data — email, domain, Bitcoin-adres | Legaal, grijze zone per jurisdictie |
| **Ahmia** | Open-source Tor-crawler met basisfiltering | Legaal, open source |
| **Torch** | Oudste Tor-zoekmotor, volledig ongefilterd | Legaal als tool |
| **EXIF metadata** | GPS-coördinaten en device-info in foto-uploads | Mechanisme reëel; grote platforms strippen het nu |

### Overdreven / onjuist in de video

- "Illegaal om te gebruiken" — Shodan en Censys zijn volkomen legale SaaS-diensten gebruikt door security teams dagelijks. *Misbruik* is illegaal, de tools niet.
- "Faucer" — waarschijnlijk samengesteld portret van Google dorking + dirsearch tools. Geen wijdverbreide tool met die naam.
- 0.03% indexed internet — oncontroleerbaar citaat, orde van grootte klopt.

---

## Directe implicaties voor Jengo's stack

### A client platform server

Shodan en Censys **hebben deze server waarschijnlijk al gescand**. Open poorten, SSL-cert, response headers zijn zichtbaar. De vraag is niet of iemand het kán vinden. De vraag is of er iets te vinden is dat je niet wilt dat gevonden wordt.

Minimale hardening check:
- Open poorten buiten 80/443 — zijn die dicht?
- Server response headers — lekken ze tech stack info (`X-Powered-By`, versienummers)?
- SQLite database path van de applicatie — is die directory nooit exposed via mis-geconfigureerd static file pad?

### IAM server

Zelfde verhaal. OpenIddict endpoints zijn vindbaar via Censys als die server open poorten heeft.

### Email-adressen in breach-dumps

`user@example.com` en `[email removed]` — beide kunnen in historische breach-dumps zitten, searchbaar via IntelX.

---

## Kernprincipe

**Obscuriteit is geen beveiliging.** Security through obscurity is al drie decennia een erkend anti-pattern. Deze tools bewijzen het in de praktijk: elke server die aan internet hangt is gescand, gecatalogiseerd, en doorzoekbaar.

Connectie met het DeepMind-artikel: beide gaan over structuur die altijd aanwezig was, maar onzichtbaar voor de gemiddelde gebruiker omdat ze de juiste tool niet hadden. Shodan/Censys zijn de "prior-free attention" voor het netwerk.
