---
title: A dead validation probe that a fix makes load-bearing must be re-audited against the real consumer (HEAD probe vs GET crawler)
source: JengoWork task 293 / seo-god PR #724 (review round, 2026-08-26)
type: pattern
date_integrated: 2026-08-26
tags: [code-review, seo-god, knowledge-sources, connectivity-probe, http-head, state-enabling, false-negative]
relevance_to_jengo: Review pattern - when a PR re-enables a previously unreachable validation check, the check's own policy (HTTP method, accepted status codes, timeout) becomes a first-time production contract and must be compared to what the real downstream consumer actually does.
---

# A dead validation probe made load-bearing must be re-audited against the real consumer

## What happened

`KnowledgeSourceController.NormalizeUrlWithProtocolDetection` (seo-god) only ran
`TestUrlConnection` for protocol-less input (`example.com`) and returned any
`http(s)://`-prefixed URL as-is. The frontend's `<input type="url">` always
requires a protocol, so from the UI the connectivity probe was effectively dead
code. Live QA (task 293, comment 2540) found a fully-qualified unreachable URL
accepted with 200. PR #724 fixed exactly what QA asked: run the probe for
protocol-prefixed URLs too.

That fix is correct - but it turns a probe that had never gated a real UI
submission into the gate for EVERY add/edit. The probe's own policy was written
years earlier for the protocol-less path and never audited: it sends **HEAD**
and accepts only 2xx/3xx. The crawler that actually consumes the URL
(`CrawlKnowledgeSource`, line ~203) uses **GET** + `EnsureSuccessStatusCode`.

Consequence: a server that answers 405 to HEAD but serves GET fine (some
app-framework endpoints, some CDN/WAF configs) is perfectly crawlable, yet
after the fix would be rejected as "Unable to connect to the URL" - a brand-new
false negative introduced by making the dormant probe live. No test caught it:
the PR's own new tests stub the handler with a method-agnostic responder, so
HEAD and GET behave identically in the suite.

## The general pattern

This is a variant of the STATE-ENABLING check (review protocol, eleventh
branch): "what could never happen before this PR that can happen now?" Here the
newly-reachable thing is not a data state but a **validation code path**. When a
PR re-enables or widens a dormant validation/probe/guard:

1. Read the guard's full policy as if it were new code (method, status-code
   acceptance set, timeout, headers, redirects), because it effectively is.
2. Find the REAL consumer of the validated value (crawler, fetcher, webhook
   sender) and diff the two policies. Any case the consumer accepts but the
   guard rejects is a false negative the PR just shipped.
3. Check the PR's tests for whether the stub can even distinguish the two
   policies (a responder that ignores `req.Method` cannot).

Fix shape used here: on `405 MethodNotAllowed`, retry with GET using
`HttpCompletionOption.ResponseHeadersRead` (no body download), plus a
regression test whose stub returns 405 for HEAD and 200 for GET. Sites that
return 4xx to both remain rejected - consistent with the crawler, which would
fail on them anyway.

## Related

- [[review-new-state-exposes-latent-untouched-code-path]] - same "the diff is
  correct, the bug is in untouched code the diff makes reachable" shape, for
  data states rather than validation paths.
- [[seo-god-github-cli-all-accounts-revoked-746]] - `gh` for this repo works
  only via vault entry (`GH_TOKEN=` inline prefix); used again here.
- Task history: 869ddtz7v/PR #569 shipped editable SourceUrl (2026-07-11);
  QA 2026-08-26 found the protocol-prefixed gap; PR #724 closed it; review
  added the 405 fallback. Merged squash `6db6e8b3`.
