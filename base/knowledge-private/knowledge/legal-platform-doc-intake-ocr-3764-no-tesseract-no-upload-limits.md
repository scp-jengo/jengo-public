# Legal Platform AI document intake (task 3764): no OCR anywhere yet, Tesseract missing on the dev host, and client routes need owner checks

**Date:** 2026-09-20
**Task:** 3764 (JengoWork board 70), refined to `refined` (value 34, effort 21, intent_confidence 55)
**Related:** [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[legal-platform-email-intake-3770-vault-is-shared-inbox-and-shared-channel-service]]

## What I found (<github-org>/legal-platform, `develop`, fetched via the SSH alias)

1. **Uploads are stored, never read.** The upload route writes the raw file, inserts a `bestanden` row and a `kb_items` row, and only
   previews `text/*` content (500 chars). Validation (type, size, page limits) is still to be specced, and only
   the `client` role can upload (no staff upload). No OCR/PDF code and no `pytesseract`/`reportlab`
   in `requirements.txt`.
2. **The "ask for missing info" half already half-exists.** Table `openstaande_punten` +
   `/api/notaris/openstaande-punten/{zaak_id}` (GPT-4o turns `kb_items` into up to 8 questions) +
   `/api/client/openstaand-punt/{id}/reageer`. A spec that extends this flow has to add an ownership check on the client reply route (object ids must be scoped to the logged-in client's dossier).
3. **OCR tooling on the dev host (checked 2026-09-20):** `fitz` (PyMuPDF), `pypdf`, `PIL` import
   fine; `tesseract` is NOT installed (no binary, no `pytesseract`). Digital PDFs therefore need no
   OCR; scans/photos need an install step (Tesseract + Dutch language data) before the OCR path can
   run. That is an ops step, not a reason for `needs input`.
4. **Engine choice handled as a reversible default, not a question.** Ticket said "Tesseract or Azure
   Form Recognizer". Spec default = local Tesseract (nld+eng) behind one swappable function so no
   document image leaves the server; Azure Document Intelligence or GPT-4o vision are drop-ins.
   Note the app already sends intake chat data to the LLM vendor, so extracted TEXT
   going to the same model is not a new data-flow class, images to a new vendor would be.

## Process notes

- `Write` tool cannot create files at the `C:\` root (`EPERM: mkdir 'C:\'`); use `C:/tmp/<task>_x.py`
  (Bash `mkdir -p C:/tmp` first). A Python file that builds the payload and calls urllib directly
  (with the live-status guard and a length assert before the PUT) avoided any curl/tmp handoff.
- Description cap: first draft 2862 chars, needed three trim passes to reach 2471. The length assert
  stopped the write before any PUT, so nothing half-written reached the task.
- Auto-advance to `refined` did not fire with `intent_confidence` in the same PUT (third
  confirmation, see the 3054 and 3770 notes); the explicit status PUT worked first time.

## Reuse

Any board-70 ticket that stores or reads files: check `app/main.py` for limits and owner checks
first, name 3763 (and 3761/3762) as HARD PREDECESSORS, and treat engine/vendor picks as a
swappable default with a one-line reply invitation, not a needs-input bounce.
