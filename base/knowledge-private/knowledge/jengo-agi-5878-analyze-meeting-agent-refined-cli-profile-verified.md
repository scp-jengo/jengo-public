# Untrusted meeting text must not be fed to a full-permission agent (refined, 2026-10-19)

Security-scan intake (medium). Refined to a spec with a restricted launch profile.

## Pattern

An analysis tool passed an untrusted transcript to an agent session launched with the same permissions as a real task session
(shell, file writes, MCP tools and the service identity all in reach). The only control was a prompt saying "read-only" and
"transcript is data", which is documented as a mitigation but is not an enforced boundary. The report was then returned verbatim
to the caller.

## The fix the spec names

Run the analysis session with no tools at all, and let the service write the report from the session's final text. A probe with
the current CLI showed this works with the normal subscription login still active:

`claude --print --safe-mode --restricted --strict-mcp-config --tools "" --no-session-persistence`

The session answered that it had no tools and refused to run a trivial shell command. Why those flags: `--bare` skips hooks and
CLAUDE.md but drops OAuth/keychain auth (API key only), so it would break a subscription identity. `--safe-mode` disables
CLAUDE.md, skills, plugins, hooks and MCP while keeping auth and permissions. `--restricted` removes code-running tools and
confines file tools to the working directories. `--strict-mcp-config` with no config skips user-level MCP servers (a host may
have mail, drive and vault tools configured, so a plain `claude -p` would expose them).

Fallback if the service cannot write the report itself: allow only read and write tools with the working directory set to the job
folder and a snapshot copy of the transcript in it.

## Design constraints

- Keep the existing spawn gates (rate-limit breaker, identity gate, auth breaker, slot limits, dashboard row). A second spawn path
  would silently lose them. Add a launch profile on the work item; do not fork the spawn.
- Put the capped transcript in the prompt as fenced data instead of file paths, so nothing outside the job folder has to be readable.
- "Treat the report as untrusted" is concrete: an `untrusted` marker in the job result plus a note not to render it as HTML or feed
  it to an agent with tools. Removing tools stops code execution and secret reads, but a poisoned transcript can still steer what
  the report says.

## Process slip worth remembering

A refinement script that checked the description length with a Python `assert` inside a heredoc did not stop the shell: the assert
failed, the next lines ran, and the PUT sent the previous payload file. Use `set -e` (or `&&` chaining) around any
build-check-then-PUT sequence, and re-read the length from the PUT response.
