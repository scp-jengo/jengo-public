# jengo-system-private: file is CRLF on disk but LF in git - `git status` says clean, the first edit would show a whole-file diff

**Task 4812 (2026-10-04).** Hit while fixing `tools/consciousness/anomaly-layer.ps1`; the same state was present in `AGENT_PROGRESS.md`.

## Pattern
In the shared `jengo-system-private` clone, some tracked files are CRLF in the working tree while the committed blob is LF:

- `anomaly-layer.ps1`: working tree 21922 bytes / 591 CRLF, HEAD blob 21331 bytes / 0 CRLF.
- `git status`, `git diff` and `git diff --stat` all report the file as unmodified.

Why it hides: the files were committed when `core.autocrlf=true` (another account or machine), so the blob is LF. This account has `core.autocrlf=false` (system gitconfig). The index stat entry (size, mtime) still matches the file on disk, so git never re-hashes it and sees no change. The moment anything rewrites the file (an edit, `touch`), the stat cache is invalidated and `git diff` shows EVERY line changed. Committing that would rewrite the whole blob to CRLF and bury the real change.

## Detect (3 seconds, before the first edit)
- `git hash-object <file>` vs `git rev-parse HEAD:<file>`: different hashes with a "clean" status = this trap.
- `git ls-files --eol <file>` shows `i/lf  w/crlf`.
- `git ls-files --debug <file>` shows `size:` equal to the CRLF size, not the blob size.

## Fix
Normalise the working copy to LF in BYTE mode (`b.replace(b'\r\n', b'\n')`), then confirm `git diff -- <file>` is empty and the hash equals the HEAD blob. Only then edit (LF-only), and check the final diff is just your change. Commit with an explicit pathspec in this shared repo (Rule 32).

## Related
- [[python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff]] - the reverse direction (a text-mode script turns LF into CRLF).
- [[committed-dist-crlf-only-diff-noise-before-staging]] - CRLF-only diff noise before staging.
- [[powershell-convertfrom-json-empty-file-null-validate-shape-not-just-no-throw-4812]] - the bug this edit fixed.
