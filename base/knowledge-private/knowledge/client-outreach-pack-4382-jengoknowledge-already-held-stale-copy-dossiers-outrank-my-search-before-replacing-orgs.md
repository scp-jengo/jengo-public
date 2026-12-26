---
title: a client outreach pack (task 4382) - the JengoKnowledge project already held a stale copy, and its per-organisation dossiers were better evidence than my web search
source: task 4382 (JengoWork board 74), review round 2, 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [a client, jengoknowledge, outreach, reviewer-claim, data-reconciliation, pdf-generator, jengowork]
relevance_to_jengo: a reviewer wrote "not registered in Jengo Knowledge" about a pack that was already there in a stale form; and I nearly replaced 8 of 50 organisations on a "no trace online" result that the app's own dossiers contradicted for 4 of them.
---

# What happened

Review round 1 sent task 4382 back with three findings. Finding 3 said the pack lived "only in the git repo, not in knowledge.a client project.com". A `GET /api/projects/karibu-mara/files` (admin key, vault) showed 122 files: INDEX.md, one dossier `NN - Name.md` per organisation (rich: ratings, pricing, booking channels, activities), and all 50 OLD script PDFs from 2026-09-27, spread over category folders, plus an empty "Outreach Scripts" folder. So the real defect was "registered but stale", and the fix was a refresh, not an ingest.

# Three things worth reusing

1. **Check the app before accepting "not in the app".** The reviewer had checked only the repo and the README. List the project's files and folders first; decide between ingest, version and delete from what is really there. Re-uploading the same name AND folder creates a new version (`FileStorageService.UploadAsync`); a different name creates a second record, so renamed scripts need an explicit `DELETE /files/{id}` (soft delete, 204; `Source` files refuse deletion, `Working` ones allow it).
2. **Per-organisation dossiers outrank a quick web search.** I replaced 8 entries because easytravel.co.ke / acaciasafaris.co.ke did not resolve and WebSearch found nothing for "Queens Lounge Talek" or "Sandgrouse Curioshop". The dossiers in the app then showed the earlier research had found a Facebook page, a Google listing (3.9/5, 38 reviews, Plus Code) and an unclaimed TripAdvisor listing for them. I restored four. Only the entries with a definitive reason stay replaced: an exact duplicate (Naboisho = ID 19), a Tanzania-based company (Enkiama, by its own site), and two the dossiers themselves say have no site, social profile or entity. Rule: before removing an organisation as "unverifiable", read its dossier in the app and the JSON's own `notable`/description; a dead website is a verify-the-business-operates note, not proof of non-existence.
3. **The dossiers also held contacts the JSON lacked** (Sala's user@example.com, Mara Masai user@example.com, Mara Crossings Camp's own site and phones). Merge nulls from the richest source before declaring "17 organisations have no contact".

# Generator bug found on the way

`_generate_pdf.py` escaped `&` twice (`safe()` then `md_to_rl()`), so PDFs printed `&amp;` for names like "A&K" or "Pollman's Tours & Safaris". Fixed by removing the second escape; a text-extract check (`pypdf`) over all 51 PDFs is a cheap regression test. Also: `__pycache__` had been committed, and the README claimed `weasyprint` while the code uses `reportlab`.

# Method that worked

Single generator (`_generate_all_scripts.py`) as source of truth for 50 scripts, TOP5-SUMMARY, INDEX.md and PRIORITEITSLIJST; a verification script checks every md and pdf for the brief's elements and does a byte-identical read-back against the app. Evidence file attached to the task satisfies the evidence gate. For a task that asks for a summary "in the task description", append to the description in plain ASCII only and re-GET (see [[jengowork-task-put-description-utf8-mojibake-task397]]).

Related: [[jengoknowledge-product-store-doc-via-rest-upload-vault-admin-key-vs-jengo-knowledge-private-4806]], [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
