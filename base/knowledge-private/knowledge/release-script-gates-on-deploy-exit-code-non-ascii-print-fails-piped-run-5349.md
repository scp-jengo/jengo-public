# A tag-after-deploy script trusts the deploy's exit code; a non-ASCII print makes that code lie when piped (jengo-listings 5349, 2026-10-12)

PR <github-org>/jengo-listings#16 added `scripts/release.ps1`: bump VERSION, commit, run `python deploy.py`, tag only if the deploy
exited 0. The rule "tag only after a successful deploy" is only as good as the exit code of the deploy command.

## The trap
- `deploy.py` ends with `print("\n✓ Deploy complete...")`. With stdout on a console Python writes Unicode fine; with stdout
  piped (an agent session, CI, `| tee`) Python 3 on Windows falls back to the locale code page (cp1252) and raises
  `UnicodeEncodeError: 'charmap' codec can't encode character '✓'`, exit code 1.
- That print is the LAST line of the script, so every upload and the service restart already happened. The wrapper reads
  "deploy failed", refuses to tag, and a retry (`-Bump none`) redeploys and fails the same way. A false negative, never a false
  positive: the failure is safe but the release can never be completed from a non-interactive session.
- Reproduce in one line: `python -c "print('✓')" | cat; echo $?` prints the traceback and 1.
- `deploy_collections.py` / `deploy_courses.py` have an em dash in their FIRST print, so they fail before doing anything
  when piped (loud, but it means they have never run from an agent shell without `PYTHONUTF8=1`).

## Fix and test
- The wrapper sets `$env:PYTHONUTF8 = "1"` before `& cmd.exe /c $DeployCommand` (affects only that process tree). Keep the
  wrapper's own source ASCII: Windows PowerShell 5.1 reads BOM-less UTF-8 as cp1252, and byte 0x93 (inside U+2713) is a curly quote.
- Regression test: run the wrapper with `capture_output=True` (so the child is piped), with PYTHONUTF8/PYTHONIOENCODING
  removed from the env, deploy command `python -c print(chr(10003))`; assert exit 0 and the tag exists. It fails without the
  fix ("Deploy failed (exit code 1)"), so it is not vacuous. Dropping the quotes avoids cmd.exe/PowerShell quote mangling.

## Reuse
- Any wrapper that gates an irreversible step (tag, publish, notify) on a child's exit code: test it with the child's stdout
  piped, not only on a console, and pin the child's encoding. Check the child's LAST output lines for non-ASCII characters.
- Review checklist item: "does the success signal survive the way an agent will actually run this?"

Related: knowledge/taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md is the same family (UTF-8 vs code page on this host), different tool.
