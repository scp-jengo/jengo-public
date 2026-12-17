---
title: Reviewing a port of a launcher/installer to another platform
type: pattern
tags: [review, bash, installer, cli, portability]
---

# Porting a Windows launcher/installer to bash: review lessons

## 1. Derive the port from the current original, not from design history

A bash port was written after the Windows template had changed a CLI flag mapping (the old flag had been removed upstream and the CLI answered "unexpected argument"). The port copied the old flag and old doc sentence. A diff of the two templates found it in a minute, and running the flag against the real binary confirmed it (flag acceptance can be tested without a model session by adding `--version`).

Rule: when reviewing "port X to platform Y", diff the new file against the current X, not against the PR description, and run every pass-through CLI flag against the real CLI once.

## 2. `shift 2` without `set -e` can loop forever

```bash
while [ $# -gt 0 ]; do case "$1" in --opt) VAL="${2:-}"; shift 2 ;; ... esac; done
```

If `--opt` is the last argument, `shift 2` fails without shifting, `$#` stays 1, and the loop spins at 100% CPU. `${2:-}` hides the missing value. Reproduce with `timeout 5 bash script --opt` returning 124. Fix: test `[ $# -ge 2 ]` before shifting and fail with a message.

## 3. Parity proof for installer ports

Run both installers with identical inputs into two scratch directories and `diff -r` (strip CRLF). It is stronger evidence than reading the scripts side by side.

## 4. Run every gate the PR template lists

The implementer's comment named some checks (privacy scan, docs check) but skipped a license-inventory check that failed. Run all of the template's gates.
