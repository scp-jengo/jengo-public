# Referrer-classifier path-qualified domain entry silently dead when matched host-only

**Task:** JengoWork 551 (SEO God board 5, <internal-url>),
PR https://github.com/owner/seo-god/pull/670, found and fixed during review
2026-08-21 (commit b31051d, merged as 57ffbe1).

## The bug

`SEO_God_Referrer_Classifier::classify()` (WP plugin, outcome-tracking channel attribution)
matches a visitor's referrer against two filterable domain lists — `search_engine_domains()`
and `ai_platform_domains()` — via:

```php
$host = wp_parse_url( $referrer, PHP_URL_HOST );
...
foreach ( self::ai_platform_domains() as $domain ) {
    if ( false !== strpos( $host, rtrim( $domain, '.' ) ) ) {
        return self::CHANNEL_AI_REFERRAL;
    }
}
```

`ai_platform_domains()` included `'bing.com/chat'` — explicitly added to distinguish Bing
Copilot/Chat from plain Bing search (which is itself in `search_engine_domains()` as
`'bing.com'`). But `wp_parse_url( $url, PHP_URL_HOST )` **never returns a path component** —
it's the host only. `strpos( 'bing.com', 'bing.com/chat' )` is always `false` (needle longer
than haystack), so this entry could never match, for any input, ever. Every Bing Chat referral
fell through to the `search_engine_domains()` loop, where plain `'bing.com'` matched instead —
silently misclassifying it as `organic_search`.

Confirmed live before fixing:

```php
php -r '
define("ABSPATH", "x");
function wp_parse_url($url, $component = -1) { return parse_url((string)$url, $component); }
function apply_filters($tag, $value) { return $value; }
require "includes/tracking/class-referrer-classifier.php";
echo SEO_God_Referrer_Classifier::classify("https://www.bing.com/chat?q=x&FORM=hpcode"), "\n";
'
# => organic_search   (expected: ai_referral)
```

## Why this survived the PR's own test suite

The plugin's standalone test file (`tests/test-551-outcome-tracking.php`) asserted
`chatgpt.com`, `perplexity.ai`, `claude.ai` all classify as `ai_referral` — every one of those
is a **plain domain entry**, which matches correctly against host alone. Nobody wrote a test
specifically for the one path-qualified entry, because adding `'bing.com/chat'` to the array
reads as ordinary list maintenance, not a distinct code path with its own reachability
requirement. A domain list mixing bare domains and path-qualified domains is a structural trap:
every bare entry proves the *matching mechanism* works, none of them prove the *path-qualified*
entries are even reachable.

## The fix

Match the AI-platform list against `$host . strtolower($path)` instead of `$host` alone (the
search-engine list is untouched — none of its entries have a path component, so no behavior
change there):

```php
$path          = (string) wp_parse_url( $referrer, PHP_URL_PATH );
$host_and_path = $host . strtolower( $path );

foreach ( self::ai_platform_domains() as $domain ) {
    if ( false !== strpos( $host_and_path, rtrim( $domain, '.' ) ) ) {
        return self::CHANNEL_AI_REFERRAL;
    }
}
```

Added regression coverage for both the fixed case (`bing.com/chat` → `ai_referral`) and the
still-correct plain case (`bing.com/search` → `organic_search`, no path segment matches the
`/chat`-qualified entry).

## Generalized pattern

Any classifier/matcher built as "does this URL belong to platform X" via a filterable/editable
domain list is vulnerable the moment **any single entry in that list contains a `/`** — a
sub-path meant to disambiguate one part of a platform from another (chat vs. search, app vs.
marketing site, API vs. UI). If the match target is derived from a host-only parse
(`wp_parse_url(..., PHP_URL_HOST)`, .NET `Uri.Host`, JS `new URL(url).host`), that one entry is
permanently unreachable — silently, with no error, misclassifying to whatever else in the list
matches next (here: the plain-domain sibling entry for the SAME underlying platform, which is
what makes the misclassification look "plausible" rather than obviously wrong).

**Detection**: whenever reviewing a diff that adds/extends a domain/pattern list consumed by a
`strpos($host, ...)`-shaped matcher, grep the list literal for any entry containing `/`. If
found, trace the match target back to its parse call and confirm it includes the URL's path,
not just its host. Don't accept the list's presence, or a passing test on a *different* entry in
the same list, as proof the path-qualified entry is reachable — verify it with a direct repro.

This is now review-protocol check "fifty-third branch" in
`jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (added same session).

## Cross-reference

Related pattern family: `DEFENSIVE-NORMALIZER-APPLIED-TO-BRANCH-THAT-DISCARDS-TAINTED-INPUT
CHECK` (a return branch that never receives the value a wrapper is supposed to sanitize) —
same shape of bug (a piece of code that looks correct in isolation but is structurally
unreachable for the input it was written to handle), different mechanism (branch reachability
vs. matcher input shape). Also see [[seo-god-outcome-tracking-idempotent-ingestion-pattern-551]]
for the sibling ingestion-idempotency pattern from the same task.
