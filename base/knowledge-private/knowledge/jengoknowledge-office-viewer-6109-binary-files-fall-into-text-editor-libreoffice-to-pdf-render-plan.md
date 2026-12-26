# JengoKnowledge Office viewer (GIT-05, task 6109): binary files fall into the text editor; LibreOffice-to-PDF render plan

Date: 2026-10-20. Refined to V8 / E5 / U3 / R40 / IC65. Part of the GIT series, read the baseline first: `jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git.md`.

## Trigger
Ticket asked to view and edit .docx/.xlsx/.pptx in the browser, with three tech options (LibreOffice server-side, docx.js/SheetJS client-side, Google Docs viewer).

## What the code actually does today (origin/develop, cb4be42)
- `FileViewerModal` (frontend/src/pages/ProjectPage.tsx) has `isText = !isImage && !isPdf`. Every other binary (docx, xlsx, pptx, zip) is read with `blob.text()` and shown as a `<pre>` of zip garbage.
- That same `isText` flag shows the **Edit** button; `saveEdit()` uploads the textarea content under the same file name with `allowNewVersion=true`. One click on Edit + Save silently replaces the current version of a .docx with garbage text (recoverable only via version rollback).
- Fix class: allow-list text types for the editor, never deny-list "image and pdf". Applies to every unknown binary type, not only Office.
- `DocumentFormat.OpenXml` is already referenced (TextExtractionService extracts docx text for RAG), so ingestion works while viewing does not.

## Facts verified on the host
- `C:\Program Files\LibreOffice\program\soffice.exe` is installed on <dev-server-ip>. `knowledge.a client project.com` resolves to that same IP, so dev and prod are one machine (deploy.py: REMOTE_SITE C:\sites\jengo-knowledge, service `JengoKnowledge`, port 5280).
- The service is NSSM `dotnet` running as **LocalSystem**: no user profile, so every conversion must pass `-env:UserInstallation=file:///<own dir>` (two soffice processes sharing one profile collide: known LibreOffice behaviour, not reproduced here).
- Headless `--convert-to pdf` for docx and xlsx: ~10 s the first time (profile creation), then 1-2 s. Converting two files with the same base name into one outdir overwrites the PDF, so use a per-conversion output directory. pptx not run (same engine, Impress).
- Google Docs / Office Online viewers need a publicly fetchable URL: unusable for private, authenticated blobs. Rejected in the spec.

## Plan written into the ticket
View = server-side LibreOffice to PDF, cached per file version next to the blob (same pattern as `FilesController.Thumbnail`), shown in the existing PDF iframe path. Edit = Download, edit in Office, "Upload new version" through the existing versioned upload (DB is the source of truth, git is a generated mirror, see baseline doc). True in-browser editing (ONLYOFFICE/Collabora) left out of scope.

## Reuse
- Any "view file type X" ticket in JK: first check the `isText` fall-through and the Edit button, not just the renderer.
- Any "convert office doc" need on this host: soffice exists, but run it with its own profile dir, a timeout-and-kill, a size cap and a concurrency cap (untrusted documents, LocalSystem).
