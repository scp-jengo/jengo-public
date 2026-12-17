# Security Policy

This repository contains documentation, patterns, templates and reference code. It does not contain credentials, personal data or live infrastructure identifiers by design.

Jengo is maintained by a small team. There are no fixed bounties or rewards, but feedback and reports are very welcome, and we are grateful for them.

## How to report

Please report security problems privately and do not open a public issue.

- Email Martien de Jong at info@martiendejong.nl.
- Once GitHub private vulnerability reporting is enabled for `scp-jengo/jengo-public`, you can also use the Security tab of the repository.

## What to include

- What you found and why you think it is a problem.
- Where: file and line, or the command or page involved.
- How to reproduce it, and which version or commit you looked at.
- If you believe a secret, personal data or client data was committed by mistake, say so, so it can be removed and rotated.

## What to expect

We read every report and will try to acknowledge it and reply as soon as we reasonably can. This is a best-effort process: we do not promise response or fix times. If you want to be credited for your report, tell us how you would like to be named.

## Scope

- Reference code under `system-public/`, `starter/` and `tools/`: report flaws such as unsafe defaults, injection, or authentication bypass.
- Content in any layer: report anything that should not be public.

## Supported versions

Fixes are made on the default branch.
