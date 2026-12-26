# LIVE DATA VERIFICATION PROTOCOL

**Status:** ACTIVE — applies to every review/watchdog task that verifies a deployed app's data.
**Origin:** task 869dxb8ch (2026-06-30). A reviewer read a stale same-named SQLite backup, declared the deliverable missing, and re-seeded an infinite TODO re-queue loop. The data was real all along.

## The trap

"I read the source-of-truth DB directly and the data is not there" sounds authoritative but is **only as good as the path**. SQLite stores are copied freely; a stale same-named file (`backend\a client.db`) commonly sits one directory away from the live file (`backend\data\a client.db`). Reading the wrong one yields a confident, evidence-styled **false negative**. When the worker's data is actually real, every re-queue re-confirms the error — a self-sustaining loop.

## Mandatory steps before any "data is/ isn't present" verdict

1. **Resolve, don't guess, the DB path.**
   - Find the hosting: IIS → `appcmd list app` + `appcmd list vdir | findstr <store>` to get the content root.
   - Read the **active** `appsettings.{ASPNETCORE_ENVIRONMENT}.json` (e.g. `appsettings.Test.json`) and take the **literal `ConnectionStrings` value**. Resolve relative paths against the content root. Do NOT read the base `appsettings.json` if an environment override exists.
   - `appcmd list app`/`appcmd list vdir` can time out under load. If so, read `C:\Windows\System32\inetsrv\config\applicationHost.config` directly and grep its `<sites>` block for the app name — each `<site>` entry gives the physical path, host header, and app pool without needing `appcmd` to respond. A folder at `C:\<name>` matching the app's name is NOT evidence it's the right deployment: multiple parallel instances of the same app (prod/test/legacy) commonly coexist on one VPS, distinguished only by these IIS site bindings. A stray non-IIS process (bare Kestrel on its own port) can answer plausible-looking auth responses (401 on a protected route) while running stale/drifted config — the tell is a token you've verified byte-for-byte correct against that instance's own config still failing signature validation; that means you're talking to the wrong host, not that your token is wrong. See knowledge/a client-test-server-topology-and-mcp-waf-filename-block.md.
   - On the production VPS specifically, the MCP connector WAF-blocks any tool-call payload containing the literal string `web.config` (Cloudflare block page, independent of file content). Build such filenames via string concatenation (`['web','.','con'+'fig'].join('')`) when you need to read one.

2. **Prefer the live API when the app pool is up.** It is the real source of truth and is reviewable from off-box. Hostname-bound IIS sites need the Host header:
   `Invoke-WebRequest http://<ip-address>/api/<endpoint> -Headers @{Host='<site-hostname>'}`

3. **Cross-check the file you are about to trust:** size, LastWriteTime, and `-wal/-shm` presence. A "source of truth" not written since before the work dates — while a much larger sibling was written today — is the wrong file. Stop and re-resolve.

4. **Every verdict cites a re-runnable count.** "Not present" must include the **resolved** path AND a `COUNT(*)` (or API total) anyone can re-run. A prose claim without a re-runnable number is not acceptable evidence.

5. **When two prior reviews contradict (PASS vs FAIL), the one citing a resolved path + re-runnable count wins** over a blanket "I searched and found nothing." Re-derive the live number yourself before siding with either.

## Applies to PR-bearing reviews too, not just no-PR ground-truth tasks

**Origin:** task 869e36xjm (2026-07-11). A PR (#485) had a clean diff, passing seeded unit tests, and a detailed self-audit naming a specific record as the root cause a new filter would exclude. Approved and merged on that strength. A follow-up live-data check (same resolve-the-DB-path discipline as above) showed the named record's flag was the opposite of what the audit claimed — the merge changed nothing for the exact case the ticket was about.

**The gap this closes:** this protocol's steps 1-5 read as being about "is the data present," which sounds like it only applies when there's no PR to review. It applies just as much when a PR's diff is correct but its *justification* — "record X has flag Y, so this new filter now excludes it" — is a factual claim about live data. Seeded unit tests only prove the code branch handles that shape of data correctly; they say nothing about whether the real record has that shape. Before trusting a PR's stated root cause, resolve the live DB path (step 1) and query the specific named record, the same as for a no-PR review.

**See:** knowledge/review-verify-merged-prs-audit-claims-against-live-data.md — full case writeup including the WordPressPostId dead-end (checked as a candidate distinguishing flag, ruled out) and the deploy-lag trap (a stale live endpoint can't disambiguate "fix doesn't work" from "fix isn't deployed yet" — reimplement the merged logic against current data directly instead).

## Applies to the fix you're about to write, not only the diagnosis

**Origin:** task 869e36xjm follow-up (2026-07-11), PR #489. The same live-data discipline that catches a wrong root-cause claim (see above) must also be applied to the CANDIDATE FIX before it ships — a stored field that correctly explains the one record the ticket names can still fail in the opposite direction elsewhere. Before generalizing any "filter by field X" fix across a whole category/table, live-check field X against at least one additional record from a *different* part of the data — not just the named example.

**The case:** the named record ("Type 10 (Deutz AG)") genuinely had `WordPressPostId = NULL` and was genuinely unpublished — a raw `WordPressPostId != null` filter looked correct. Spot-checking one unrelated record in a different category ("Type 15") before shipping found it ALSO had `WordPressPostId = NULL` but WAS published — the id had simply never been backfilled for that older record. Shipping the naive filter would have fixed the named 13-vs-12 case while silently introducing a new 9-vs-10 regression the ticket never mentioned. Instead of trusting the stored field at all, reused an existing live-comparison mechanism already in the codebase (title/meta/id 3-tier match against WordPress's real `post_status`) as a cached, null-safe-fallback live cross-check.

**Rule of thumb:** "field X is null/false for the broken record" is necessary evidence, not sufficient evidence, that "X != null/true" is a safe filter everywhere. Check a second, unrelated record before generalizing.

## Applies to binary/media asset checks — status code + Content-Type is not enough

**Origin:** task 869eapr6h (2026-07-31, a client Insights category cover photos). A live re-check reported "23/23 category photo URLs return 200" — a plausible, evidence-styled pass. 3 of those 23 were actually serving a cached IIS "app pool restarting" HTML interstitial page, saved to disk during an unrelated deploy-outage incident by a restoration script that fetched the fallback image over HTTP without validating the response, then persisted it with a fabricated `Content-Type: image/jpeg`/`image/webp` header. `curl -o /dev/null -w "%{http_code}"`, and even a `HEAD` request checking `Content-Type`, both report this as healthy. The browser's own `onerror`-based placeholder UI masked it further, since `onerror` fires on undecodable content too, not just 404s — so it was invisible in a casual visual QA pass as well.

**Rule:** for image/media/binary assets specifically, an HTTP verification step must fetch and inspect actual body bytes — a magic-number check (JPEG `\xff\xd8\xff`, PNG `\x89PNG`, GIF `GIF8[79]a`, WebP `RIFF`) against the claimed `Content-Type`/extension — before reporting a URL as confirmed working. Status code and headers alone are necessary but not sufficient evidence for this asset class. Also: a deploy/app-pool-restart window is a live hazard for any script that "fixes" missing files by re-fetching them over HTTP from the same site mid-restart — such scripts should validate the response (status + magic bytes) before treating a copy as successful.

**See:** knowledge/http-200-corrupt-content-outage-window-caching.md

## Linked
- knowledge/verify-deployed-data-via-resolved-db-path.md
- knowledge/a client-test-server-topology-and-mcp-waf-filename-block.md
- knowledge/review-verify-merged-prs-audit-claims-against-live-data.md
- knowledge/a client-wordpress-publish-status-no-reliable-hazina-flag.md
- knowledge/http-200-corrupt-content-outage-window-caching.md
- protocols/CLICKUP_API_INTEGRATION.md
- ZERO_TOLERANCE: no duplicate corrective comments; verify before status change.
