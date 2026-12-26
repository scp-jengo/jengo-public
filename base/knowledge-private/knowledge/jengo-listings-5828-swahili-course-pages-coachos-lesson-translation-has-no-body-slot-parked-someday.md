# Jengo Listings 5828 - Swahili course pages: CoachOS lesson translations have no body slot (2026-10-18)

Refinement of "Swahili language option for course pages on test.a client project.com". Ended `someday` (not `refined`), V34/E8/U5/R12, ic 72 (creation pipeline had pre-filled V55/E3/U34/IC85; all overwritten with this session's judgment).

## What is not obvious
- **CoachOS cannot store a translated lesson body today.** `CursusLesVertaling` (backend/Coach.Api/Models/Dtos.cs) is `{Titel, Samenvatting}`; `PUT /api/cursussen/lessen/{id}/vertalingen` binds only those, and `LeesLesVertalingen` deserializes into that typed DTO, so any extra key written straight into `CursusLes.VertalingenJson` (an `inhoudHtml`, say) is silently dropped from API output. `InhoudHtml` is a plain column with no per-language variant. The sibling data-prep task (Store Swahili translations ... vertalingenJson, board 8) therefore either extends the DTO or only gets titles across. The listings task names this as its first Done-when.
- `sw` is not in CoachOS `PersonaHulp` language names (en/nl/de/fr/es); the translation dictionary keys are free strings so storage works, but chat/persona do not know Swahili. Keep `data-lang="en"` on the embed widget.
- Every `/api/cursussen*` endpoint is `RequireAuthorization`: no anonymous course feed, the adapter needs a credential (a client project tenant admin, vault per the migration task). The list endpoint filters `Status == "gepubliceerd"` even for coaches; the detail endpoint returns concept courses to a coach by id. So enumerate via the list and still assert the status.
- `vertalingen` for course and lessons come back in the same payloads for ALL languages, so one pull yields en + sw without switching a user language.

## Listings side (jengo-listings, origin/develop)
- Learn template hard-codes `<html lang="en">`, canonical = `/courses/<slug>/learn/`, rewrite `^courses/([^/]+)/learn/?$`; no hreflang anywhere. `Jengo_Listings_SEO::set_meta` prints og:locale = get_locale().
- Learn pages are not in the sitemap (detail pages only), so hreflang goes in the head, not in sitemap xhtml:link.
- The LIVE learn page (checked 2026-10-18) emits only canonical + description: no og:*, no JSON-LD. The deployed plugin lags develop, so social-preview checks on the sw page need the current plugin deployed first.
- No coachos adapter on develop yet (migration task phase B is in flight, no branch on disk).
- `fields_json` flows to the PHP template untouched (`item_to_dict` returns `fields`), so `fields.translations.sw` needs no service change; list responses already carry the heavy `content_html`, doubling it for sw is worth a size check.

## Decisions taken in the spec (inference, flagged in the task comment)
- Own address `/courses/<slug>/learn/sw/` rather than `?lang=sw` (hreflang wants distinct crawlable URLs).
- Sw page only when EVERY lesson is translated; adapter logs `sw incomplete: x of y`. Avoids a `lang="sw"` page with English bodies.
- Redirect 302 to the English page when no sw data, same as the existing missing-content fallback.

## Parking rule
the owner's description said "EXPLICITLY NOT to be executed yet" and both predecessors were `busy`. A `refined` task can be promoted into the todo flow automatically, so a fully specified but deliberately deferred task goes to `someday` (score-first backlog lane, orderindex above refined, no auto-promotion). Spec is complete, so pulling it later is one move.

## Tooling
- `test2.a client project.com` (named in the migration task) does not resolve; the host is `test.a client project.com`.
- `python C:\...\vault-api.py` with backslashes inside the Bash tool came back empty (keylen 0); forward-slash `C:/...` worked.
- 2485-char description cap with ASCII only: build script with `assert len(desc) <= 2485` caught 3173, 2798, 2621 before any PUT; task links cost ~170 chars each, so the description used short anchors and the exact-title links went in the comment.

Related: [[jengo-listings-5724-a client project-source-site-vs-live-collections-gap-map-quotes-tools-courses-members]], [[coachingplatform-547-courses-lms-already-shipped-stale-reimplementation-comment]].
