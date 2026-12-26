# MaaLink Ride · hosting, performance & scaling analysis

Datum: 2026-10-10 · bron: sessie the owner + Jengo (capaciteitsvraag HostAfrica VPS → optimalisatieplan → distributed/microservices-pad)
Repo: a client-ride · prod: NSSM op de productieserver · zie ook memory `project_maalink_ride_deployment.md`

## 1. Capaciteit huidige architectuur per server-tier

Load-profiel gemeten in code (niet geschat):

- Driver `LocationPinger.tsx`: HTTP POST, throttled op **max 1 ping per 7s**
- Passenger pinger: zelfde patroon · trip-share pagina pollt elke 8s
- Geen WS in de CLIENT; de API heeft WEL al een volledige Socket.IO-hub (`apps/api/src/realtime/hub.ts`) met rooms (user/ride/admins) en een **optionele Redis-adapter** (`REALTIME_ADAPTER=redis`) voor multi-instance · zie `deploy/DEPLOY.md` "Realtime at scale" (sticky sessions vereist)
- Per actieve rit ≈ 0.4-0.6 req/s (driver ping + passenger ping + status-polling), lichte Postgres-writes per ping

Capaciteit (modelmatig, nog niet load-getest):

| Setup | Concurrent rides | Rides/dag | DAU |
|---|---|---|---|
| Windows VPS 2vCPU/4GB ($31.96, HostAfrica) · huidige stack | ~150-250 | 3.000-5.000 | ~3.000-6.000 + 300-600 drivers |
| Linux C4 2vCPU/4GB ($28.12) · huidige stack | ~250-350 | | Windows-OS eet 1.5-2GB; Linux ~0.4GB → bijna 2× effectieve RAM |
| Linux C4 · NA optimalisatieplan (§2) | ~1.500-2.500 | 30.000-40.000 | **30.000-50.000** + 3.000-5.000 drivers |

HostAfrica Linux-prijzen (10-10-2026): C3 2vCPU/2GB/80GB = $18.72 · C4 2vCPU/4GB/100GB = $28.12 · C5 4vCPU/8GB/200GB = $56.24. Windows-premie is dus maar ~$4/mo, maar de echte winst is de vrijgekomen RAM.

## 2. Optimalisatieplan (max users per server) · taken op board 42

Volgorde = impact per effort:

1. **Locatie + ridestatus over de bestaande Socket.IO-hub** i.p.v. HTTP-poll per 7s. Client-werk: LocationPinger/PassengerLocationPinger/status-polling omzetten naar socket emits + server-push. Scheelt ~90% request-overhead (auth-lookup + middleware per ping vervalt).
2. **GPS-pings niet meer per stuk naar Postgres.** Last-known-location in een in-process Map (dat leest de matching ook); trip-pad gebatcht persisteren (per 30-60s of bij trip-einde). Grootste DB-last verdwijnt. GEEN Redis op single-box.
3. **Linux + Docker Compose** (compose file bestaat al in deploy/, nooit prod-gedraaid). Caddy/nginx i.p.v. IIS → origin-cert (CF Full i.p.v. Flexible), HTTP/2, compressie.
4. **Cloudflare edge-caching**: lange TTL op `/_next/static/*`, passenger-publiekspagina's static/ISR. Domein is al CF-proxied; dit is gratis capaciteit.
5. **API compileren** (esbuild → JS) i.p.v. `tsx` op src in prod. Klein, triviaal, meenemen in het Docker-image.
6. **Matching-query index-vriendelijk**: bounding-box op geïndexeerde lat/lng of geohash-kolom; mag niet O(alle drivers) zijn.
7. **Metrics + load-test**: req/s, WS-connections, event-loop lag, PG-querytijd + een simulator met duizenden fake drivers. Maakt van modelcijfers meetcijfers.

Expliciet NIET nu: Redis, clustering, read replicas, k8s · pas nodig voorbij ~1.000 concurrent rides.

Risico op schaal: niet capaciteit maar single-box availability → dagelijkse off-server backup van de pg_dump wordt verplicht.

## 3. Distributed pad (wanneer één server niet meer genoeg is)

**Geen microservices als eerste stap.** Gefaseerd, elke stap getriggerd door een GEMETEN bottleneck:

- **Stage 1 · monolith uitschalen**: N identieke API-containers achter LB. Enige benodigde wijzigingen: (a) live-location map + WS-fanout naar Redis pub/sub · de Socket.IO Redis-adapter zit er al in, alleen aanzetten + sticky sessions; (b) LB (CF als entry + round-robin origins, of klein Caddy-VPSje). Postgres blijft single op eigen box. Draagt tot ~150.000-250.000 DAU voor ~$120-180/mo (2-3 API-nodes + Redis + PG).
- **Stage 2 · extraheren langs echte naden, één voor één**: (1) realtime/location-service (andere scaling-karakteristiek: veel connections, geen DB), (2) matching als aparte worker op Redis-locaties, (3) payments is AL apart (jengo-commerce). Monoliet houdt: auth, ride lifecycle, admin, compliance · die delen data en veranderen samen.
- **Stage 3 · data splitsen** (pas op echte schaal): read replica voor admin/reporting → trip-history naar append-only storage → regionale partitionering (ride-hailing shardt natuurlijk per stad).

Organisatorische uitzondering: een service eerder afsplitsen is wél zinnig zodra een tweede dev een domein end-to-end bezit (bv. a team member payments/compliance). Service-grenzen die ownership volgen werken; grenzen puur "voor scalability" rotten.

## 4. Kernprincipe

Containerized, goed gefactorde monoliet + metrics = microservices kunnen UITSTELLEN tot een meting de beslissing afdwingt; dan is het een weekend werk i.p.v. een rewrite. Het optimalisatieplan (§2) is tegelijk de voorbereiding op het distributed pad (§3).
