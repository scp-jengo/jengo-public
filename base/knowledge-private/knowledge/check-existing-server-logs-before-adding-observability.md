---
title: Check existing server logs before writing new observability code
source: task 869ebjybb (a client-platform, PR #742) — 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [observability, logging, debugging, wordpress, php, deploy, autoloader, root-cause-analysis]
relevance_to_jengo: prevents shipping speculative instrumentation for a symptom whose real cause is a completely different subsystem, and shows FTP-only access is still enough to pull real evidence when SSH isn't available
---

# Check existing server logs before writing new observability code

## Core Claims

1. A task that asks to "add logging to diagnose an intermittent 500" is a request for
   a diagnosis, not literally a request for more log lines — the two are not the same
   thing, and the task's own suspected-cause section can be wrong.
2. Before writing any new instrumentation, check whether the platform's EXISTING error
   log already captured the failure. On any real web host (shared DirectAdmin/LiteSpeed,
   IIS, PHP-FPM+nginx) a PHP Fatal error already produces a full stack trace with a
   timestamp in the standard error log — no code change makes that happen, it already
   happens today.
3. FTP-only access (no SSH) is still enough to retrieve this evidence on typical shared
   WordPress hosting: rotated log archives are commonly exposed under a `logs/` directory
   at the FTP root (e.g. `Jul-2026.tar.gz`, `.1`, `.2`, ... one per day) alongside the
   `public_html/` webroot. Download + `tar -xzf` + grep is enough; no shell on the host
   required.
4. Correlate by exact timestamp, not just by URL path. The reported symptom's URL guess
   can be wrong (task 869ebjybb named `/types/{slug}/` based on the CPT rewrite slug;
   the real live URLs were taxonomy-prefixed, `/chiron-family/chiron-super-sport/` etc.)
   — grep the access log for ` 500 ` first, THEN match by timestamp/client/user-agent to
   find the corresponding request, rather than assuming the URL shape from the CPT
   registration.

## Key Concepts

- **Symptom-driven instrumentation guess vs. root cause.** A task author sees "500s on
  image-heavy pages" and reasonably suspects the image pipeline. That's a hypothesis, not
  a diagnosis. Treat suspected-function lists in a task description as a starting search
  location, not a confirmed cause — verify against real evidence before trusting it, same
  as any other unverified claim.
- **Non-atomic deploy + filesystem-based autoloader = transient "Class not found".** A
  custom `spl_autoload_register` that does a live `file_exists($file)` + `require $file`
  (a client-insights.php's plugin autoloader, ~line 18) has no problem in steady state, but
  is exposed to a real race if the deploy process overwrites plugin files one-by-one over
  FTP instead of an atomic release-directory swap (`rename()`). A request landing mid-write
  can hit `file_exists()` in the exact window a class file is being replaced → PHP Fatal
  Error → 500, self-resolving instantly on retry, and NOT reproducible outside an active
  deploy window. This is why an intermittent site-wide 500 that "never happens twice on the
  same URL" and "cannot be reproduced on demand" should raise a deploy-timing hypothesis
  alongside any code-level one.

## Key Relations

- Task's suspected cause (image cache/resize functions) → turned out unrelated to the
  actual 3 reported 500s (confirmed via server log timestamps matching to the millisecond).
- Custom filesystem autoloader + non-atomic FTP deploy → transient `Class not found` fatal
  → matches "intermittent, self-healing, deploy-adjacent, not reproducible on demand"
  signature exactly.
- Existing PHP/LiteSpeed error log → already answers "which function, what failed, what
  timestamp" for any FATAL error, without any code change — the real gap for THIS incident
  was "nobody looked at the log yet," not "no logging exists."

## Architecture / Mechanism

Shared hosting (DirectAdmin-style) commonly rotates and archives error+access logs daily
under an FTP-visible `logs/` directory, retaining several days as `.tar.gz`, `.tar.gz.1`,
`.tar.gz.2`, etc. Each archive contains `{domain}.log` (access log, Apache/nginx combined
format) and `{domain}.error.log` (PHP/application fatal errors with full stack traces,
LiteSpeed-tagged `[lsapi:error]`/`[lsapi:warn]`). Pulling and grepping these costs a few
curl calls and is dramatically cheaper than writing, shipping, and waiting on new
instrumentation to fire again.

## Implications for Jengo

- On any "diagnose an intermittent failure" task where the target host is reachable (FTP,
  SSH, or an admin panel with log access), pull the existing error/access logs FIRST and
  try to match the reported symptom by timestamp before writing new logging code. This can
  turn "wait for a recurrence" into "already diagnosed" within the same session.
- Still ship the originally-requested observability if it has independent value for a
  different failure class (silent/non-fatal failures the existing log wouldn't catch) —
  don't skip the task just because the specific historical incident is explained. But say
  so explicitly rather than implying the new logging caused the diagnosis.
- When the real fix is a different kind of change than what the task scoped (here:
  deploy-process atomicity vs. "add logging"), file it as its own task rather than
  expanding scope inside the current PR — a deploy-process change is a different risk
  class and deserves independent review.

## Connections to Existing Knowledge

- Complements the existing "trust file:line evidence over a blanket dismissal" guidance
  used in ClickUp task-history triage (see the TODO-dispatch prompt's item (c)) — here the
  same discipline applies to a task's OWN stated hypothesis, not just a prior agent's.
- Related to `a client-platform-frontend-auth-bypass-for-playwright-verification.md` and
  other a client-specific live-verification patterns — this is another case of "the live
  environment has more signal than the repo."

## Actionable Takeaways

- Before instrumenting a suspected failure path, ask: does the platform already log fatal
  failures somewhere I can reach (FTP/SSH/panel)? Check that first.
- When matching a historical symptom to log evidence, use exact timestamp + client
  IP/user-agent correlation, not just URL-path pattern matching — the reported URL shape
  can itself be a guess that turns out wrong.
- A repeating "same bug, 3 different proximate symptoms within seconds, from the same
  client, self-resolving on retry" pattern is close to diagnostic of a deploy-timing race
  in any codebase using a live filesystem-check autoloader (custom `spl_autoload_register`,
  not a precompiled Composer classmap).
