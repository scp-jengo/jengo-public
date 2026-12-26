---
title: A reviewer's literal suggested code fix can be technically wrong — verify it against real framework behavior before deploying, even mid-fix
source: task 1090 (SEO God, PR #793), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [wordpress, code-review, verification, self-correction, live-deploy]
relevance_to_jengo: Jengo's own review comments are a routine input to the TODO-fix flow; this documents a real case where following one literally, without independently verifying its premise, produced a live regression that a same-session live re-check caught within minutes.
---

# Reviewer-suggested fix based on a wrong technical premise — caught by live re-check, not by trusting the suggestion

## Core Claims

1. A prior Jengo review-session on PR #793 (task 1090, example.com RSS feed discovery tags)
   correctly diagnosed a real bug — the plugin's new feed-link toggle would emit duplicate
   `<link rel="alternate" type="application/rss+xml">` tags on any client site whose theme
   already renders them natively (a client project.com was cited as exactly this case) — but its
   suggested fix (`!has_action('wp_head', 'feed_links')`) was based on a plausible-but-wrong
   assumption about WordPress core internals.
2. WordPress core registers `feed_links()` on the `wp_head` action **unconditionally**, in
   every install, via `wp-includes/default-filters.php`. It is `feed_links()` itself that
   no-ops via an internal `current_theme_supports('automatic-feed-links')` check — the
   *action being hooked* and *the function actually rendering anything* are two different
   facts, and only the second one is theme-dependent.
3. Because of this, `has_action('wp_head', 'feed_links')` is **always true** on any real
   WordPress site, and using it as a "has native output already fired" gate silently
   suppresses the guarded feature everywhere — including on the one site (example.com)
   that had the original problem the whole PR exists to fix.
4. Implementing the reviewer's literal suggestion, deploying it via the established FTP
   surgical-patch precedent for this task's live site, and then doing a routine live curl
   re-check (the same VERIFICATION GATE habit used throughout this session) surfaced the
   regression within minutes — the feed link tags had disappeared from example.com's
   own homepage, the opposite of the task's whole purpose.
5. The correct gate is `current_theme_supports('automatic-feed-links')` — the exact check
   `feed_links()` itself uses internally — which is only true when the theme opted in.

## Key Concepts

- **Action-hook registration vs. function-body early-return.** WordPress core frequently
  registers a hook unconditionally and lets the callback itself decide whether to do
  anything (`current_theme_supports`, `is_admin()`, capability checks, etc.). `has_action()`
  only proves the callback is *wired*, never that it *will render output* for the current
  request. Any guard meant to detect "will this native feature actually produce visible
  output" must replicate the callback's own internal gate, not just check whether it's hooked.
- **Reviewer suggestions are hypotheses, not ground truth**, even when they come with correct
  reasoning about the higher-level bug (the duplicate-tag risk here was real and correctly
  identified) — the reasoning being right doesn't make the proposed mechanism right.

## Architecture / Mechanism

The failure sequence:
1. Review comment (accurate bug diagnosis + a specific proposed one-line fix) → implemented
   the fix exactly as suggested, without independently checking whether
   `has_action('wp_head', 'feed_links')` genuinely tracks theme-support state.
2. Deployed via FTP to the live site (established precedent in this repo's AGENT_PROGRESS.md
   history for example.com-specific surgical patches).
3. Routine post-deploy `curl` re-check (the same discipline the VERIFICATION GATE requires
   for every live change) showed zero feed-link tags on the homepage — a regression, not
   the expected "unaffected, since example.com's theme never had automatic-feed-links
   support in the first place" outcome.
4. Cross-checked via WebSearch/WebFetch against developer.wordpress.org's own `feed_links()`
   reference to confirm the internal `current_theme_supports()` check exists, then corrected
   the guard, re-tested (including a new test-suite case for the "theme already supports
   automatic-feed-links" scenario), redeployed, and re-verified live — restored within the
   same session, no separate incident.

## Implications for Jengo

- The VERIFICATION GATE's existing rule ("a real curl/browser re-check, not the agent's own
  claim") already would have caught this eventually — but the closer lesson is to run that
  re-check **immediately after implementing a reviewer's suggested fix**, not just at the end
  of the session right before posting the ClickUp comment. Treating a review comment's
  proposed *mechanism* (as opposed to its diagnosis of the *problem*) as something to verify,
  not just transcribe, is the generalizable habit — this applies to any suggested fix that
  invokes framework/library internals (a hook, an API flag, an ORM behavior) rather than pure
  application logic the reviewer wrote themselves.
- When a fix touches shared, already-deployed production code (not just a PR diff), the
  cheapest possible verification loop is: deploy → curl immediately → if wrong, the blast
  radius is minutes, not a full review cycle. This is a good default even under time pressure.

## Connections to Existing Knowledge

- Complements the existing VERIFICATION GATE protocol in the orchestration prompt (live
  curl/browser re-check before status advance) — this is the same discipline applied one step
  earlier, to an intermediate deploy, not just the final one.
- Relevant to `rules/verification-first.md`'s point that an agent's own "it works" claim is
  never the verification — here the *reviewer's* claim (a suggested fix) needed the same
  scrutiny an agent's own uncorroborated claim would.

## Actionable Takeaways

- When implementing a CHANGES REQUESTED review comment that names a specific technical
  mechanism (a hook name, a framework function, an API check) rather than pure business
  logic, spend one extra step confirming that mechanism actually behaves as described before
  shipping it — a quick doc lookup or WebSearch is cheap compared to a live regression.
- For any fix touching an already-deployed production site, re-verify live immediately after
  each deploy step, not only once at the end of the session.
