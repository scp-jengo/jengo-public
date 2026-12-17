---
title: Documentation acceptance: re-run every claim, then let a fresh reader try it; vendor CLI flags drift
type: pattern
tags: [documentation, verification, acceptance-criteria, sub-agent, vendor-drift]
---

# Making a documentation set trustworthy

## Situation

A previous session wrote a large documentation set (about 15 docs) and ended before verifying it. It read well. Reading it was not enough: roughly 17 statements were wrong or stronger than the evidence (for example "the launcher reads the config file", "the repo is public", "guaranteed learning loop", an invented count, an unchecked vendor-behavior claim).

## What worked

1. Re-run every documented command and factual claim instead of proofreading: real installs on the supported shells, the update procedure end to end on a scratch copy, and every count.
2. A negative test for each checker you ship. The docs checker was run against copies with five planted defects (missing file, broken link, bad anchor, orphan doc, bad version) and had to fail.
3. An independent fresh reader: a foreground sub-agent given only the doc folder, a scratch path, hard safety rules and a few comprehension questions, with none of the author's conclusions. Its critique found what the author cannot see: a placeholder clone URL for a private repo, no security contact, example tags that did not exist, undefined jargon, two docs listing startup files differently, phrases stronger than the status page. Cheap relative to the value for "understandable from docs alone" criteria.
4. Check sibling open PRs before filing a follow-up, so a defect already fixed elsewhere does not produce a duplicate task.

## Vendor CLI flag drift

A launcher mapped a "run unattended" option to a vendor CLI flag that a newer CLI version rejected ("unexpected argument"). A documented vendor flag is a claim with a version. Verify with `<cli> <flag> --help` against the installed version and write the version next to the claim.

## Reuse

For "docs must stand alone" or release-readiness tasks: list claims and re-run them, recording version and date on a status page that separates verified, reported and unverified; ship the checker with a negative test; do one foreground fresh-reader pass; put owner decisions (license, security contact, files to strip before publishing) into a release checklist.
