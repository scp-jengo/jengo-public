---
title: CoachOS demo login 4899 - a "team" login never existed; the demo tenants use their seeded demo credential, fixed by aliasing a demo coach login
source: JengoWork task 4899 (Coach OS board 8), no code change
type: pattern
date_integrated: 2026-10-09
tags: [coachingplatform, coachos, demo, login, vault, admin-api]
relevance_to_jengo: next time a CoachOS demo login "stops working", diagnose via the platform admin API + live login probes before touching anything
---

# 4899: CoachOS demo login for team presentations

**Diagnosis (10 min, all read-only first):** the login endpoint matches `Email == name OR Id == name` per tenant (tenant optional, falls back to host map/default tenant). Live probes showed the seeded demo coach and participant logins of the demo tenants work; no tenant had a user `team`; the spoken/typed variant of the demo password (with a space) never matches the seeded one. So the "regression" was a wrong credential, not a broken account.

**Fix:** through the platform admin API (authenticated with the admin credential from the vault), the coach login of one demo tenant was given the extra alias `team`; the coach Id and the password stay unchanged, so the old login still works. Reversible: set the email back. Verified live with the vault record and a Playwright run (login, then the Trainingen / Kennisbank / Instellingen screens). No repo change.

**Reusable bits:**
- The admin tenant list and per-tenant coach endpoints show every tenant and its coach login name without touching the DB; the branding endpoint returns 200 for unknown slugs (not an existence check).
- Aliasing a login by changing the coach `Email` is safe while `Id` stays: login also matches `Id`.
- A credential-fetch helper prints JSON with the password in clear: parse it in-process, never mask it with a text filter keyed on the wrong field name (test your redaction mask on a dummy value first).
- The demo password is the well-known seed default; weak by design, so demo tenants must never hold real data.

Related: [[coachos-iam-login-tenant-domain-callback-same-host-cookies-4465]], [[coachos-tenant-without-settings-answers-as-default-yin-yoga-persona-3872]].
