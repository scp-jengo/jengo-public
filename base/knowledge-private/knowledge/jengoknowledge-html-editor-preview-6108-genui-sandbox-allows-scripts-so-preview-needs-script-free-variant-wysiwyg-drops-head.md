# JengoKnowledge HTML editor + preview (GIT-04, task 6108): the GenUI sandbox allows scripts, so the preview needs its own script-free variant

Date: 2026-10-20. Refined to V5 / E5 / U2 / R35 / IC60, status refined. Part of the GIT series; the baseline note is
`jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git.md` (read it BEFORE drafting
any GIT-xx spec, see "Process" below). Sibling: `jengoknowledge-office-viewer-6109-binary-files-fall-into-text-editor-libreoffice-to-pdf-render-plan.md`.

## Trigger
Ticket: edit .html files via a WYSIWYG (TipTap/Quill) or source editor, live preview in an iframe, "no script injection
possible", save via GIT-02. One-line Done-when (open, edit, preview, save, commit).

## What the code does today (origin/develop, read with git show, nothing checked out)
- `FileViewerModal` (frontend/src/pages/ProjectPage.tsx): .html is not markdown/image/pdf, so it renders as plain text in
  a `<pre>`; Edit is a bare `<textarea>`, Save is `uploadFile(... allowNewVersion=true)` plus the commit-message policy
  hook (`useRequireCommitMessage`, task 4944). No preview of any kind.
- frontend/package.json has NO editor library (no CodeMirror, Monaco, TipTap, Quill). GIT-03 (6106) is where the editor
  dependency lands; GIT-04 must reuse it, not add a second one.
- `lib/genuiArtifact.ts` + `components/GenUiHtmlArtifact.tsx` (GENUI-06) already do sandboxed srcdoc iframes. Per its
  header the iframe is `sandbox="allow-scripts"` (no allow-same-origin) and the CSP meta is
  `script-src 'unsafe-inline'`. That is correct for LLM mini-apps and WRONG for previewing a repo file: `buildArtifactSrcDoc`
  injects a `genui` bridge script and a resize-reporter script, both of which need scripts to run.
- `FilesController.DownloadFile` returns `File(stream, mimeType, file.Name)` (a download name makes ASP.NET send
  Content-Disposition: attachment). `git grep` for nosniff / Content-Security-Policy / X-Frame-Options in Program.cs
  found nothing, so there is no global header safety net: a preview must never be a URL to the content endpoint.

## Decisions written into the ticket
1. **Preview = srcdoc iframe with an EMPTY `sandbox` attribute** (no allow-scripts, no allow-same-origin, no allow-popups),
   CSP meta first: `default-src 'none'; style-src 'unsafe-inline'; img-src data: blob:`. CSP does not stop navigation,
   so a leading `<base target="_blank">` plus no allow-popups keeps links inert. Reuse the doctype-strip + CSP-first idea
   from genuiArtifact.ts, not `buildArtifactSrcDoc` itself.
2. **"Sanitization" means the preview cannot run anything, not that the saved file is rewritten.** A sanitizer on save
   would silently delete legitimate `<script>`/inline handlers from real pages. Acceptance: saved bytes == editor text.
3. **WYSIWYG left out of scope.** TipTap/Quill rebuild the document from a schema and drop `<head>`, `<style>`,
   `<script>`, unknown attributes on save; on whole HTML files that is silent data loss. (Design knowledge about
   ProseMirror/Quill, not tested here.) Source mode is needed either way, so a WYSIWYG toggle can be a follow-up. The
   ticket's own wording ("WYSIWYG of source") made this an inference: intent_confidence 60, flagged in a comment.
4. A no-script preview cannot run the resize reporter, so the pane needs a fixed or user-resizable height.
5. Relative images/CSS do not resolve in a srcdoc iframe; v1 documents that limitation instead of building a path resolver.
6. **Sequencing: GIT-03 (6106) is the only HARD predecessor; GIT-02 (6105) is soft.** The spec first said both. GIT-03's
   refined spec (read after publishing mine) saves through the existing versioned save endpoint and lets GIT-02 hook the
   server-side version write ("this editor needs no change when it lands"), so GIT-04 only needs GIT-02 for the
   "commit visible in the git remote" assertion. Corrected by comment, because the task was already refined. Over-stating a
   dependency matters here: GIT-02 sits behind GIT-01 (V13/E8) and the repo-first vs DB-first decision.

## Process
I wrote the whole spec before reading the series baseline note. It said JengoKnowledge is database-first (every document
version is already a commit in version history; the git mirror rebuilds only every ~5 minutes), which made my How-to-test
line "assert a new commit in the repo's git log" wrong for a DB-first save. The task was already at refined, so per the
live-status-guard rule the fix was an additive comment, not a description re-PUT. Rule of thumb: for any ticket that is one
of a numbered series created together (GIT-01..11 here), `ls knowledge | grep <series or task ids>` BEFORE the first
draft, and re-GET the already-refined siblings you depend on (GIT-03 was refined by a parallel session while I worked);
a sibling refined earlier the same day may have written the baseline or changed the dependency picture. Cost this time:
two correction comments (30696, 30698) on a ticket that a first-pass read of the series would have specced cleanly.

## Reuse
- Any "preview untrusted HTML/markup" feature: empty sandbox + CSP-first srcdoc, and check whether an existing
  sandboxed component trusts scripts before copying it.
- Any ticket that says "sanitize" for an editor: ask whether it protects the viewer (preview) or mutates the stored
  content; the second is almost never wanted for files in a repo.
- Description cap trap: 2485 chars is tight once two full-title task links are in the Done-when; I tripped the length
  assert three times before the PUT (the assert-before-PUT order meant no bad write reached the live task).
