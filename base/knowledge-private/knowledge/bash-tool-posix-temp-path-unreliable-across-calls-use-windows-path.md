---
title: Bash tool — a /c/temp/... write in one call can be unreadable by path in the very next call; use C:\temp\... (or C:/temp/...) directly instead
source: task 2931 (JengoWork board 5, TODO session, 2026-09-07)
type: discovery
date_integrated: 2026-09-07
tags: [bash-tool, windows, path-translation, clickup-api, infrastructure-gap]
relevance_to_jengo: affects every session on this host that writes a JSON body file with python then reads/curls it by path in a SEPARATE Bash tool call — a recurring pattern in the ClickUp/JengoWork comment-posting protocol
---

# Bash tool — POSIX `/c/...` path unreliable across separate tool calls on this host

## Core Claims

1. On this Windows orchestration host, the Bash tool's shell is Git Bash/MSYS, which maps
   `/c/...` to `C:\...`. Within a SINGLE Bash tool call, writing a file via
   `python -c "open('/c/temp/x.json','w')..."` and immediately reading it back
   (`print(open('/c/temp/x.json').read())`) in the SAME call succeeds and prints the real
   content.
2. Confirmed failure: in the VERY NEXT, separate Bash tool call, `ls -la /c/temp/x.json` (or
   `stat`) reported "No such file or directory" for that exact same path — even though nothing
   else touched the file. This happened twice in one session (once for a `ls -la /c/temp/`
   directory listing that also outright timed out and had to run in the background, once for a
   file written seconds earlier by `python -c ...`).
3. The fix that worked immediately and consistently: use an explicit Windows-style path directly
   in the python call, e.g. `r'C:\temp\comment_2931_body.json'` (or `C:/temp/...`), with
   `os.makedirs(os.path.dirname(path), exist_ok=True)` before the write. `stat`/`curl
   --data-binary @C:/temp/...` then worked reliably on every subsequent call for the rest of the
   session.
4. This session also independently observed "Shell cwd was reset to C:\jengo\projects" appended
   after several Bash tool calls (not tied to any command the session issued) — the working
   directory silently reset between calls at least twice. This is circumstantially the same
   symptom family (state not surviving between separate Bash tool invocations on this host) but
   was not proven to be the same root cause as the `/c/temp` path issue above.
5. This matters specifically for the ClickUp/JengoWork comment-posting protocol
   (`jengowork-task-put-description-utf8-mojibake-task397.md` and the sibling comment-mangling
   doc both already recommend writing the body to a file first, then `curl --data-binary @file`)
   — that exact write-then-curl pattern is where this bit: the write succeeded, but a `/c/temp/...`
   path reference in the *next* tool call silently failed to resolve.

## Mechanism (unconfirmed, worth testing further)

Not root-caused this session — plausible candidates: (a) the MSYS `/c/` automount is
re-established fresh per Bash tool invocation and can race with a very recent write from a
different subprocess tree, (b) each Bash tool call may spawn a genuinely separate shell process
rather than reusing one, and Windows file-system caching/mapping between the two isn't always
coherent for a `/c/` path specifically, while a native `C:\` path bypasses that translation layer
entirely and is unaffected. Not enough evidence yet to say which.

## Implications for Jengo

- When writing a JSON body file in one Bash call and referencing it (via `curl -d @path`,
  `stat`, `cat`) in a LATER, separate Bash call, use an explicit Windows-style path
  (`C:\temp\...` or `C:/temp/...`) for the write, not `/c/temp/...` — even though both resolve
  to the same file, only the Windows-style path was confirmed reliable across calls this
  session.
- If a `stat`/`ls`/`curl --data-binary @/c/...` unexpectedly reports "No such file or directory"
  for a file just written moments earlier, don't assume the write itself failed or that the
  directory doesn't exist — retry with the equivalent `C:\...` path before concluding the file
  is genuinely missing or attempting to create the directory again.
- Prefer doing the write AND the read/curl of a given temp file within the SAME Bash tool call
  when practical (as the existing ClickUp protocol already does for some steps) — this sidesteps
  the cross-call reliability question entirely, at the cost of a slightly more complex single
  command.

## Connections to Existing Knowledge

- `jengowork-task-put-description-utf8-mojibake-task397.md` / the inline-curl UTF-8 mangling
  doc — both already establish "write the body to a file, then `curl --data-binary @file`" as
  the standard workaround for a different bug (argv UTF-8 mangling / server-side mojibake). This
  doc adds a THIRD, orthogonal gotcha specifically about which path FORM to use for that file
  once you've decided to write it.
- `dev-server-ip-is-localhost.md` and other host-specific quirks in this knowledge
  base — same pattern of "this specific orchestration host has an environment quirk worth
  encoding," filed separately since the root cause and mitigation are unrelated.
