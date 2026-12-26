---
title: Maa Ride 5296 (Perf 1/7) - moving pings and status to Socket.IO: the HTTP poll and ping carry two things the ticket did not name
source: JengoWork task 5296 (board 42, a client-ride), backlog refinement 2026-10-12
type: discovery
date_integrated: 2026-10-12
tags: [a client-ride, socket-io, polling, refinement, perf]
relevance_to_jengo: before removing a poll, list everything that rides on it; here payment confirmation and a driver-block signal did.
---

# Maa Ride 5296 - what the refinement found

## Core Claims
1. The ticket's code claims hold on origin/develop: hub.ts has rooms and JWT auth but no inbound location events; both pingers POST every 7s; useRide(rideId, true) polls every 5s.
2. The server already pushes ride:status (rideService) and ActiveRide already listens for ride:status and ride:driver_location, so the status half is mostly "stop polling while the socket is connected, refetch on reconnect".
3. Hidden dependants of the poll/ping: (a) M-Pesa payment confirmation (payment events go to admins only, the passenger screen learns via the 5s poll); (b) the driver ping response carries commissionBlocked / licenceExpired, which sets the driver offline server-side and drives onBlocked in the app, so a socket ack must return them.
4. HTTP routes have zod validation and ownership checks (driver role; passenger owns ride and ride is in a pickup status). Socket handlers must repeat them and add a per-connection rate limit, since HTTP rate limits do not apply.

## Actionable Takeaways
- Extract one shared function per ping type used by the HTTP route and the socket handler; Perf 2/7 (5297) changes the DB writes in the same driver path, so build 5296 first.
- The "~90% of request processing" figure is unmeasured until Perf 7/7 (5302).

## Connections
- [[a client-ride-5298-linux-docker-migration-refined-compose-already-exists-caddy-flexible-loop-bootstrap-trap]] - same Perf series
