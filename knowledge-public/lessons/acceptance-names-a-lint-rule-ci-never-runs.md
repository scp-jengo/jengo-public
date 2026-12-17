---
title: An acceptance criterion names a lint rule that the repo's CI ruleset does not run
type: lesson
tags: [engineering, review, process]
---

# An acceptance criterion names a lint rule that the repo's CI ruleset does not run

A task's "done when" said a specific PHPCS sniff (`WordPress.Security.SafeRedirect`) must report no warnings. The PR had four green CI checks, but the repo's `phpcs.xml.dist` registered only a different, narrower sniff on a short file list. The named sniff had never run in CI, on this PR or earlier ones. The author's comment claiming zero warnings was an unverified claim.

"CI is green" proves only that CI's configured checks pass. Before accepting it as evidence for a stated acceptance criterion, read what the check actually runs.

Independent run, ignoring the repo's scoped config: `vendor/bin/phpcs --standard=WordPress-Extra --sniffs=<Full.Sniff.Name> path/to/file.php` (needs `composer install` for the coding-standard dev dependency).
