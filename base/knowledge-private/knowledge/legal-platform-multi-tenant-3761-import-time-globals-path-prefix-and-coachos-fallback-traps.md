# Legal Platform 3761 (multi-tenant foundation): everything tenant-shaped is an import-time global, and CoachOS has two behaviours not to copy

**Date:** 2026-09-20 - **Task:** 3761 (JengoWork board 70), refined to `refined`, value 55 / effort 21 / intent_confidence 60.
**Related:** [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-dossier-engine-3763-zaken-table-exists-free-text-status-nullable-client-link]], [[legal-platform-admin-portal-3767-platform-admin-role-and-pipe-to-curl-not-gated]]

## What the code said (develop, 60eede8, fetched via the `github.com-<github-org>` SSH alias)

The ticket was two Dutch sentences ("slug-based isolation, instellingen.json per tenant, migration pipeline, see CoachOS").
`app/main.py` (1727 lines, one file) has no tenant concept, and the coupling is wider than the DB:

1. **Import-time globals, not just `DB_PATH`.** `DB_PATH`, `UPLOADS_DIR`, `config` (from `config/notaris.json`),
   `SYSTEM_PROMPT` and `INTAKE_SYSTEM` (f-strings built from `config['ai_persona']`, `config['kantoor_naam']`) are all
   evaluated once at import, and `init_db()` also runs at import. `_render_doc_html` / `_render_print_page` read the
   global `config` too, so per-tenant branding has to reach PDF headers, not only templates.
2. **52 `get_db()` calls with no argument** -> a ContextVar set by a pure ASGI middleware avoids touching every call site;
   `BaseHTTPMiddleware` and DB access in streaming/background work after the response starts are the traps to test
   (`portal_chat` streams, then saves in a background function). `get_db()` must raise with no tenant, never default.
3. **~90 hard-coded absolute paths in 15 templates** (`href="/notaris/aanvragen"`, `fetch('/api/portal/chat')`), so a
   `/{slug}/` prefix is mostly a mechanical template rewrite, and slugs must not collide with today's top-level route
   names (login, portal, notaris, api, static, client, chat, intake, verify, logout).
4. `bestanden.pad` stores an absolute filesystem path -> adoption of the demo uploads needs relative paths or a rewrite.
5. Seed/helper scripts (`seed_demo.py`, `seed_portal.py`, `seed_video.py`, `check_db.py`, `pregen_doc.py`) hard-code
   `notaris.db`; `test_flow.py` hits `http://<ip-address>:8765/api/login` unprefixed.
6. Some legacy routes carry no auth guard yet. Tenant-scoping keeps them inside one office's DB; guarding them is 3762.

## CoachOS reference (C:\projects\coachingplatform, backend/Coach.Api/Services)

Pattern to copy: registry DB (`AdminDbContext.Tenants`, unique slug) + `data/tenants/{slug}/coach.db` + per-tenant
`instellingen.json` + idempotent `TenantInitService.InitialiseerSchema` + startup adoption of the legacy single-tenant DB
into the default tenant + `TenantBackupService`. Two behaviours NOT to copy into legal documents:
- `TenantContext.EffectiveSlug` silently falls back to `DefaultTenant` for an empty/invalid slug -> a typo'd slug serves
  another office's data. Spec: unknown slug = 404, deactivated = 403.
- `InstellingenService.LeesVanPad` swallows a JSON parse error and returns defaults -> a broken settings file silently
  produces a nameless office and default persona on notarial documents. Spec: block that tenant with a clear error.

## Design defaults chosen (reversible, stated in the spec)

Path prefix `/{slug}/` (works on one hostname, so independent of 3772's open subdomain decision; host-based resolution
can be added later in the same middleware). DB-per-tenant is the only real isolation on SQLite (no schemas). New
tenants get NO user accounts (never a default password; first admin is 3762's one-time setup). Knowledge base stays
shared (3766 owns it).

## Sibling overlap to watch

3761 introduces the pytest + TestClient harness (`tests/conftest.py`, temp data root, two-tenant fixture, stubbed OpenAI);
3763's refinement text said the runner would come from 3762's PR. 3762 hard-depends on 3761, so 3761 lands first and the
others reuse it.
