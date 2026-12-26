---
name: refinement-verify-non-git-plugin-via-live-ftp-before-refined-3346
description: When refining a task whose entire scope is a live-only, non-version-controlled third-party plugin file, live-verify the root cause and the proposed fix's data dependency over FTP before setting intent_confidence and moving to refined -- don't just trust the prior session's citation.
---

# Refinement-phase live verification for non-git third-party code (task 3346)

Task 3346 (a client Insights) was a follow-up split off task 3331: the Simple
Translation Manager (STM) WordPress plugin's hreflang injector allegedly never
emits alternate-language links on taxonomy/archive pages, because
`Hreflang::inject()` only resolves a post via `is_singular()`. The plugin has
no git repo -- it exists only on the live WP host filesystem, reachable by
FTP (vault credential for the project, bare IP
since Cloudflare proxies the hostname).

The task description already contained a full root-cause writeup from the
session that split it out of 3331. Normally a refinement pass doesn't need
its own investigation pass when the description already reads like a
finished spec -- but for scope that lives ONLY on a filesystem with no
version control, no CI, and no code review trail, the citation is unusually
easy to get subtly wrong (wrong line number after an unrelated deploy, a
table name that doesn't actually exist, a query pattern invented rather than
copied). Trusting it uncritically risks shipping an `intent_confidence: 90`
on a spec nobody actually re-checked against the live file.

**What was done:** pulled `includes/class-hreflang.php` over FTP directly
(`ftplib.FTP().retrbinary(...)`, decode utf-8, write to a scratch file) and
confirmed line-for-line that the cited root cause (`is_singular() ?
get_queried_object() : null`, `has_translated_content()` always false for a
non-`WP_Post`) is real in the CURRENTLY deployed file, not just true at some
earlier investigation. Also pulled `class-database.php` and confirmed the
proposed target table (`wp_stm_term_translations`) actually exists with the
expected columns, and pulled `class-frontend.php` and found an EXISTING
query against that exact table (`Frontend::filter_term()`) to cite as the
pattern to mirror -- turning "propose a plausible-sounding fix" into "here is
the copy-paste-ready query, already proven to work in this same plugin."
Also confirmed both cited theme template files
(`archive-bcc_type.php`, `taxonomy-bcc_category.php`) exist in the git repo
as named.

**Why this matters generically:** for any refinement task whose scope is
code NOT in a git repo (a live-only plugin, a vendored dependency, a
config-only third-party install), the description's own prior citations are
not self-verifying the way a git-tracked file's `grep` hit is -- there's no
commit history, no diff, no CI proving the file still says what a previous
session's paste claims. A live read during refinement (cheap: read-only FTP,
no implementation risk) either confirms the spec is solid enough to warrant
a high `intent_confidence`, or catches drift/staleness before it costs a
wasted TODO-dispatch implementation cycle.

**Reuse:** before setting `intent_confidence` on a refinement task that cites
specific line numbers/function names/table names in a live-only,
non-version-controlled file, spend one cheap read-only fetch (FTP/SSH/API,
whatever the source allows) re-confirming those exact citations against the
CURRENT live file -- not just the task description's prior paste. If the
fix's solution requires a new dependency (a DB table, a helper function), one
extra grep across sibling files in the same plugin for an existing analogous
pattern (as here) meaningfully lowers implementation risk and belongs in
Technical notes as a concrete pointer, not just a proposed approach.

See also: `a client-test-server-ipv4-blocked-ipv6-works-plus-rest-meta-registration-gap.md`
(FTP/IP-pin mechanics for this same WP host) and
`refinement-decision-proposal-not-bare-diagnosis-1573.md` (the sibling
principle for genuine forks -- this task had no fork, so no decision
proposal was needed, just fact-verification).
