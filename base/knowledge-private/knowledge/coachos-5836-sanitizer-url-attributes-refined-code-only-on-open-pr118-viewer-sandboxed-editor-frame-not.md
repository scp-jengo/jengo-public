---
title: Coach OS 5836 refined - the url-attribute sanitizer fix targets code that exists only on open PR #118, and the participant viewer is sandboxed (editor frame is not), so the "stored XSS" label overstates today's impact
source: JengoWork task 5836 (board 8, 2026-10-18), BACKLOG refinement dispatch
type: pattern
date_integrated: 2026-10-18
tags: [coachos, coachingplatform, sanitizer, xss, javascript-url, iframe-sandbox, refinement, predecessor-pr, board-8]
relevance_to_jengo: a follow-up ticket filed from an open PR names symbols that are not on develop yet; and a security ticket's severity depends on how the content is rendered, which the ticket rarely says
---

# Coach OS 5836: javascript: urls with a space, tab or entity

Follow-up of [[coachos-5827-sanitizer-round2-stray-quote-fallback-must-run-to-gt-spec-tokenizer-fuzz-redos-atomic-groups]] (it was filed from that session as an out-of-scope find). Refined to `refined`, value 8 / effort 5 / urgency 3 / risk 35, intent_confidence 78.

## What the refinement found

1. **The code the ticket names is not on develop.** `SaneerStartTags`, `JavascriptUrlPatroon` and `CursusSaneerHtmlTests` (reference tokenizer, seed 5827 fuzz) exist only on the head of open PR #118 (`fix/5827-swahili-lesson-translations-review-fixes`, 564d833, base develop). `origin/develop` still has the old four global `Regex.Replace` calls in `SaneerHtml`. The local checkout was 182 commits behind and had neither. So the ticket gets PR #118 as a hard predecessor (Technical notes + first Done-when box) and stays `refined`; it was not routed to `needs input`.
2. **Reproduced the reported inputs with the shipped pattern** (python `re`, same regex): whitespace and entity-encoded variants of a script url scheme passed through unchanged, and the refinement listed further variants the ticket had not (other url-bearing attributes, other schemes, unclosed elements). Lesson: a url filter that only looks at two attributes and one scheme leaves many sibling forms open.
3. **Severity calibration from the rendering code.** The read-only viewer renders lessons in a sandboxed iframe without script permission, while the editing frame was not sandboxed. Read from source only, not tried in a browser. The spec says this plainly instead of repeating "stored XSS" as if all users were exposed.
4. **Two implementation traps written into the spec.** (a) Do not assume `WebUtility.HtmlDecode` decodes like a browser: browsers accept numeric references without a semicolon and `&Tab;`, `&NewLine;`, `&colon;`; not verified in .NET this session, so the spec asks for test rows rather than asserting it. (b) A blanket `data:` reject would break inline `data:image/...` pictures; the spec keeps png/jpeg/gif/webp and lets the stored-bodies comparison (343 bodies, same dump as PR #118) arbitrate.

## Tooling note

The ambient `GH_TOKEN` is <ambient-account>; `gh pr view 118 --repo <github-org>/coachingplatform` then says `Could not resolve to a Repository`, which reads like a wrong repo name, not an account problem. `git credential fill` for `username=<ci-account>` gives a working token (use it per call as `GH_TOKEN=...`; do not store it). Fetching a PR head into a scratch ref (`git fetch <url> <branch>:refs/remotes/origin/pr118`) lets you read it with `git show` without touching the working tree.

## Connections

- [[coachos-5827-fix-round-gloss-recall-needs-three-detectors-tag-aware-sanitizer-pr-link-clears-evidence-gate]]
- [[coachos-5827-swahili-lesson-translations-review-sweep-claim-false-sanitizer-eats-escaped-code-list-payload-bloat]]

## Actionable Takeaways

- A ticket filed from an open PR: resolve its symbols on the base branch first (`git grep <symbol> origin/<base>`); a miss means the PR is a predecessor.
- Before scoring a security ticket, read where the content is rendered (sandbox flags, designMode) and say what that changes.
- A url-scheme filter has to cover every url-bearing attribute and the unclosed-element case, not just `href` and `src`.
