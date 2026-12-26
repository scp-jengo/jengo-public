---
title: CoachOS 5827 - Swahili lesson bodies: 111 migrated lessons show en+sw stacked, no body slot in lesson translations, editor round trip would erase an unmodelled key, sw is not an allowed language
source: JengoWork task 5827 (Coach OS board 8), BACKLOG refinement dispatch; read-only probes of live CoachOS 1.1.19 (tenant a client project) + public CodeHub API; guard fired, comment only
type: pattern
date_integrated: 2026-10-18
tags: [coachingplatform, coachos, a client project, codehub, swahili, vertalingenjson, translation, live-status-guard]
relevance_to_jengo: before storing "translations" in any system, read the DTO the API actually round-trips - a key written straight into the JSON column is invisible on read and is wiped by the next editor save
---

# 5827: store Swahili lessons of the migrated CodeHub courses

Sibling of [[jengo-listings-5828-swahili-course-pages-coachos-lesson-translation-has-no-body-slot-parked-someday]] (that note found the "no body slot" gap from the listings side; this one adds the data census and the write-side traps).

## Census (verified two ways: public CodeHub API and live CoachOS lesson API)
| Course (CoachOS id) | Lessons | Mixed en+sw in InhoudHtml |
|---|---|---|
| HTML (1) | 45 | 15 |
| CSS (2) | 46 | 46 |
| JavaScript (3) | 41 | 0 (no sw in source) |
| Python (54) | 50 | 50 |
Total 111 lessons. Migration task 5818 folded the source fields 1:1, so every migrated lesson shows English AND Swahili stacked: the CodeHub site hides one with CSS (`.lesson-content .sw-content{display:none}`, `body.lang-sw` flips it); CoachOS has no such rule. This is a visible defect on the published courses today, independent of any Swahili feature.

## Source shape (codehub.a client project.com, anonymous)
- `GET /api/courses` -> list; `GET /api/courses/{slug}` -> lessons; `GET /api/courses/{slug}/{lessonSlug}` -> `content`, `simpleExplanation`, `deepExplanation`, `challenge`, `summary`.
- HTML/CSS use `content` with several `div.en-content` / `div.sw-content` pairs, each with its own h2. Python has empty `content`; the four other fields each hold one en + one sw div. JavaScript fields hold no language divs.
- CoachOS Python lessons carry four migration-added English h2s OUTSIDE the divs (In simple terms, Deep dive, Challenge, Summary). CodeHub's own Swahili labels (its i18n bundle): Maelezo Rahisi, Uchambuzi wa Kina, Changamoto, Muhtasari - use those, do not invent Swahili.

## CoachOS write-side traps (origin/develop, version 1.1.19 live)
- `CursusLesVertaling` is `{Titel, Samenvatting}` (Dtos.cs). `GET /api/cursussen/lessen/{id}` returns `vertalingen` through that record, so an `inhoudHtml` key written into `CursusLes.VertalingenJson` is invisible on read.
- Worse, the lesson editor builds its state from that lossy GET and `PUT .../vertalingen` serializes the whole dictionary back: the first title translation a coach saves would ERASE the stored Swahili body. `JsonSerializerOptions.Web` ignores unknown members silently, so no error anywhere. Fix order: add `InhoudHtml` to the record (+ round-trip test), deploy, then load via the coach API.
- `TaalToegangHulp.HeeftVertaling` counts ANY non-empty value in a language entry, so a body-only `sw` entry already makes a lesson "available in sw" once the tenant is multilingual.
- `sw` is not an allowed language: tenant `Talen`/`Taal`/`StandaardTaal` accept only nl/en/de/fr/es (InstellingenEndpoints.cs ~308-316, AuthEndpoints.cs ~207) and the a client project tenant is `talen: ["en"]`, so `MeertaligeTenant` is false, gating is a no-op and no language switch is shown. Translation dictionary keys are free strings, so STORING sw works; SHOWING it needs the tenant-language change (exposure follow-up).
- Lesson list endpoint carries no `status` field and returns only published courses to everyone; detail by id works for a coach.

## Session pattern: guard fired by a claim 13 s after creation
Task was created pre-scored (V55/E3/U55/IC90, same creation-pipeline prefill as 5828) and its status flipped backlog -> busy 13 s after creation, long before the first investigation finished. The 5th-branch rule applied: no description/status/score PUT, one additive findings comment (id 28239) with the premise correction, plus the suggested plan and an honest ic estimate (~70) in prose. Cheap check that avoided a clobber: re-GET status immediately before the PUT (the build/diff chain stopped on `5827 busy`).

## Tooling
- `vault-api.py credential <project> <cred>` prints a banner then JSON with a `"password"` field; parse in-process, never print. `project-creds` lists names/usernames (coach login for a client project = [vault], platform admin [vault]).
- Login: `POST /coaching/api/auth/login {gebruikersnaam, wachtwoord, tenant}` (not `naam`).
- A quoted Bash heredoc halved backslashes in a Python regex (`[^"\]` instead of `[^"\\]`) and turned `"\n"` into a literal newline: write helper scripts with the Write tool, never through a heredoc.

Related: [[coachos-a client project-tenant-4819-already-provisioned-kb-empty-import-via-website-crawler-embed-trigger]], [[coachingplatform-content-language-vs-interface-language-1342]].
