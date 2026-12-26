# Legal Platform akte-uitleg series (task 5606): the "MVP" ticket describes a prototype that was already committed the day the tickets were filed

**Date:** 2026-10-22 - **Task:** 5606 (JengoWork board 70), refined to `refined` (value 21, effort 13, urgency 8, risk 40, intent_confidence 62; the seeded value 8 / effort 5 were overwritten).
**Related:** [[legal-platform-multi-tenant-3761-import-time-globals-path-prefix-and-coachos-fallback-traps]], [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-legal-library-3766-static-md-prompt-stuffing-and-kb-items-name-collision]], [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[jengowork-task-put-description-utf8-mojibake-task397]], [[taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43]]

## What I found (<github-org>/legal-platform, `develop` == `main` == c7225e6)

1. **The series 5606-5611 was filed 2026-10-15 15:14** (upload/segmentation, editor, secure client viewer, tenant module switch, pilot, Mendix link; all `backlog`, only value/effort seeded). Commit `ef67d5b` "akte-uitleg module (upload, passage-indeling, AI uitleg genereren, goedkeuring, deellink)" landed on `main` at 17:01 the same day, pushed straight by the repo owner, no PR. `3f252d1` (security hardening) and `c7225e6` (interactive viewer + `seed_akte_uitleg_demo.py`) followed on 10-21. So a board-70 ticket that reads greenfield needs `git log origin/develop -- app/main.py` before any spec is drafted.
2. **Gaps between the prototype (`app/main.py`, section AKTE UITLEG) and the ticket text**, each verified in the code: text cut at 8,000 chars in `extract_text_from_upload` and only `tekst[:6000]` sent to the passage split (long deeds silently lose most of their text); the LLM returns `originele_tekst` per passage and that is stored as-is (the fallback splits on blank lines), so the "original" can be reworded; no file hash, document version, page or offset; no extraction check; explanations come from the model's memory plus a hard-coded `BWB_WETTEN` link table, not from the tenant knowledge, with no uncertainty flag; `_genereer_passages` does `DELETE FROM akte_passages` so re-splitting destroys approved/edited passages; no `tests/` folder.
3. **Clean-install trap:** `requirements.txt` lists 5 packages and not `pdfplumber`, `PyPDF2` or `python-docx`. On a clean install `extract_text_from_upload` hits `ImportError`, falls out of the `if` chain and ends in `path.read_text(errors="ignore")[:3000]`, i.e. binary garbage that is then segmented and explained without any error. The dev host has all of them (pdfplumber, pypdf, fitz, docx, reportlab, pytest, httpx).
4. **"Check the predecessors first" has to be answered from code, not ticket status:** 3761 (multi-tenant) reads `todo` but its isolation slice shipped in `5599afa` on 2026-09-20 (`tenants/<slug>/config.json`, `data.db`, `akte_uploads/`, `get_tenant_db(slug)`); 3762 (roles/IAM) is not built (`rol` is `notaris`/`client`, SHA-256 hashes); 3766 (legal library) is `someday`. The "tenant knowledge base" that exists today is `tenants/<slug>/knowledge/*.md` read by `get_tenant_knowledge`, with four hard-coded keys used in prompts; `kb_items` is case facts, not legal sources (see the 3766 note).
5. `seed_akte_uitleg_demo.py` contains an anonymised samenlevingscontract with fictional parties: a ready acceptance fixture for "anonymised deed -> every passage linked".

## Judgement calls (all in the confidence comment, none escalated)

Sharing is blocked here on failed extraction only, the approval gate stays with the editor ticket; scanned PDFs are marked failed instead of OCR'd (OCR belongs to the intake ticket); the prototype moves into its own package `app/akte_uitleg/` with the same URLs ("afzonderlijke module"); sources are the tenant knowledge files behind a small adapter so the future legal library can replace them. Scope split with siblings is by title link, never by bare number.

## Tooling gotcha: comment POST mojibakes non-ASCII even from JSON escapes

`POST /api/v2/task/{id}/comment` with a pure-ASCII JSON body containing `ë` stored `cli\xc3\xabnten` (UTF-8 bytes read as Latin-1), verified by re-GET. `PUT /api/v2/comment/{id}` returns 405 and comments cannot be deleted, so the damage is permanent. This extends the two older notes: the comment note blamed client-side argv mangling and the description note said the server stores mojibake; here the payload was already ASCII-escaped, so the server-side decode is the culprit for comments too. A task title containing a non-ASCII letter therefore cannot be used verbatim as link text: write the plain-ASCII spelling, or check the stored text with `ascii()` right after the POST and accept the deviation.

## Process notes

Description drafting went 2880 -> 2472 chars in four trim passes (the cap counts ~25 newlines). What worked: a build script outside the repo with length + ASCII asserts, `BODY=$(python build.py) && [ -n "$BODY" ]`, a live-status re-GET in the same chain, then `printf | curl --data-binary @-`; name+description in the first PUT, then value/effort/urgency/risk/intent_confidence/status in a second PUT, which moved the task to `refined` on the first try (no err/gate in the body).

## Reuse

Any board-70 akte-uitleg ticket (5607-5611): read this note and the prototype first; 5607 owns approval/version history/audit, 5608 owns the secure client viewer (share-link hardening), 5609 the module switch, 5610 the pilot. For any "build X" ticket filed in a series: check same-day commits on the default branch before specifying greenfield.

## Connection and process note (added after the wrap-up)

**Sibling note, same day:** [[legal-platform-mendix-integration-5611-share-link-public-no-client-link-platform-admin-default-password-live]]. The 5611 session read the same prototype independently, reached the same facts (share-link behaviour, no client/dossier link on `akte_uitleg`) and lists 5606 as a HARD PREDECESSOR; its other findings are outside this ticket.
**Process miss:** the batch-series paragraph in the refinement skill asks for the series note on origin, every sibling's current description AND comments, and a repeat right before the final PUT. I read the five sibling descriptions but not their comments or the origin notes before writing, and only checked afterwards. No conflict turned up (5607-5610 still had zero comments, 5611's refinement agrees with the scope split), but a concurrent refinement of 5611 had landed while I worked, so the check is worth doing first.
