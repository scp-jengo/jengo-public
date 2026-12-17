---
title: Untrusted text (a transcript) must not be fed to an agent session with full permissions
type: pattern
tags: [security, prompt-injection, agents, least-privilege]
---

# Analyze untrusted text with a tool-less session

## Pattern

An analysis tool passed an untrusted meeting transcript to an agent session launched with the same permissions as a real task session (shell, file writes, MCP tools, the service identity). The only control was a prompt saying "read-only" and "the transcript is data", which is a mitigation, not an enforced boundary. The report was then returned verbatim to the caller.

## Fix

Run the analysis session with no tools and let the service write the report from the session's final text. With the Claude CLI this worked while the normal subscription login stayed active:

`claude --print --safe-mode --restricted --strict-mcp-config --tools "" --no-session-persistence`

The session answered that it had no tools and refused a trivial shell command. Why these flags: `--bare` skips hooks and CLAUDE.md but drops OAuth/keychain auth (API key only), which would break a subscription identity; `--safe-mode` disables CLAUDE.md, skills, plugins, hooks and MCP while keeping auth; `--restricted` removes code-running tools and confines file tools to the working directories; `--strict-mcp-config` with no config skips user-level MCP servers (a host may have mail, drive and vault tools configured, which a plain `claude -p` would expose).

## Design constraints

- Keep the existing spawn gates (rate-limit breaker, identity gate, slot limits). A second spawn path would silently lose them: add a launch profile, do not fork the spawn.
- Put the capped transcript in the prompt as fenced data, so nothing outside the job folder must be readable.
- "Treat the report as untrusted" is concrete: mark it untrusted in the result and do not render it as HTML or feed it to an agent with tools. Removing tools stops code execution and secret reads, but a poisoned transcript can still steer what the report says.

## Process slip

A script that checked a description length with a Python `assert` inside a heredoc did not stop the shell: the assert failed, the next lines ran, and the PUT sent the previous payload. Use `set -e` or `&&` chaining around any build, check, PUT sequence and re-read the result from the response.
