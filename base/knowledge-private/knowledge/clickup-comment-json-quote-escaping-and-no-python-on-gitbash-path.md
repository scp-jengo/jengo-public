---
title: Posting a ClickUp comment containing literal double quotes via curl -d breaks JSON parsing; python3/python are absent from this host's git-bash PATH entirely
source: task 869egbvpy (a client Insights, onboarding tour review — PR #1062)
type: pattern
date_integrated: 2026-08-15
tags: [clickup, curl, json, git-bash, python, orchestration-host, tooling]
relevance_to_jengo: Every ClickUp comment-posting call in the review/implement/refine flows uses curl -d with a hand-built JSON string; a comment that quotes UI copy or file text (very common in a review verdict) silently breaks with a cryptic JSON_001 error, wasting retry cycles that look identical to genuine rate-limiting.
---

# ClickUp comment JSON quoting + missing python3 on this host

## Core Claims

1. **Hand-building `{"comment_text":"..."}` inside a bash double-quoted string and passing
   it to `curl -d` breaks the instant the comment text itself contains a literal `"`** (e.g.
   quoting a UI string like `"The Vault"` or `"Menu"` — extremely common in a review comment
   that cites exact copy). Bash does not escape those inner quotes for JSON; the resulting
   payload has unbalanced quotes and ClickUp's API returns
   `{"err":"Expected ',' or '}' after property value in JSON at position N","ECODE":"JSON_001"}`.
   This error looks superficially similar to the already-documented rate-limit response
   (`{"err":"Rate limit reached","ECODE":"APP_002"}`) in that both are terminal-looking `err`
   JSON with no `id` — a naive retry-loop that only checks for `"id"` in the response will
   burn through all its retries on a JSON_001 without ever fixing the actual cause, since
   the malformed payload is byte-for-byte identical on every retry.
2. **`python3` and (bare) `python` are not on PATH in this Bash tool's git-bash shell on
   this host at all** — not a path-translation issue like the sibling gotcha in
   `dotnet-run-background-pid-mismatch-and-gitbash-python-path-gotchas.md`, but a flat
   "command not found." Confirmed twice in the same session (parsing a ClickUp task JSON
   response, and an attempted `python3 -c` one-liner). `php` (PHP 8.5.6 CLI) **is** present
   and works fine for both JSON encoding and quick one-off scripts.

## Mechanism

- JSON requires every literal `"` inside a string value to be escaped as `\"`. When a bash
  script does `COMMENT='...text with "quoted words"...'` and then embeds `$COMMENT` inside
  a JSON literal written directly in the `-d` argument, the shell performs zero JSON-aware
  escaping — it only handles bash's own quoting rules, which are unrelated. The unescaped
  `"` characters terminate the JSON string value early, so everything after them for the
  rest of the payload becomes a "no comma or `}` found" parse error at some deep byte offset.
- ClickUp API errors have a uniform `{"err": "...", "ECODE": "..."}` shape whether the cause
  is rate limiting, malformed JSON, or anything else. `.get("comments", [])`-style silent
  defaults are the already-documented risk for GET responses (see
  `clickup-api-v2-gotchas-and-seogod-map.md`); the POST-comment analogue is a retry loop
  that checks only `grep -q '"id"'` and retries blindly on ANY `err` response, including one
  that will never succeed no matter how many times it's retried.

## Implications for Jengo

- **Never hand-interpolate free-form text (especially anything quoting UI copy, file
  contents, or a verdict listing exact strings) directly into a JSON literal inside a bash
  `-d` argument.** Build the JSON payload with a real encoder instead:
  ```bash
  php -r '
    $text = file_get_contents($argv[1]);
    $json = json_encode(["comment_text" => $text], JSON_UNESCAPED_UNICODE);
    file_put_contents($argv[2], $json);
  ' comment.txt comment.json
  curl -s -X POST ".../comment" -H "Authorization: $API_KEY" -H "Content-Type: application/json" \
    --data-binary "@comment.json"
  ```
  Write the raw comment text to a plain `.txt` file with a heredoc (`cat > comment.txt <<'EOF' ... EOF`,
  quoted delimiter so bash does zero interpolation inside it), then let `php -r`'s
  `json_encode()` do the escaping. This sidesteps both the quoting bug and the earlier
  Windows-path `curl -d @file` gotcha referenced in `LIVE_DATA_VERIFICATION_PROTOCOL.md`
  (that gotcha was about `curl -d @file` mismatching Windows paths; `--data-binary @file`
  with a same-shell-relative path, as used here, avoided it).
- **On a JSON_001 (or any non-rate-limit) `err` response, do not keep retrying the identical
  payload** — the rate-limit backoff protocol (10s, 3-6 attempts) only makes sense for
  `APP_002`. Any retry loop for ClickUp POSTs should branch on `ECODE`: back off and retry
  only for `APP_002`; for anything else (`JSON_001`, auth errors, etc.), stop immediately and
  fix the payload — retrying a malformed payload is pure waste and, worse, looks identical
  to "still rate limited" in the log, masking the real bug.
- **Don't assume `python3`/`python` exist on this orchestration host's git-bash PATH.** Where
  a quick script is needed for JSON parsing, text munging, or a throwaway verification
  harness, `php -r '...'` or `php script.php` is a confirmed-working fallback on this host
  (also useful for PHP-repo review tasks specifically, since it's the same runtime the
  reviewed code will execute under). Plain `grep -o`/`sed` is sufficient for simple
  field-extraction from ClickUp JSON responses and avoids the dependency question entirely.

## Connections to Existing Knowledge

- [[clickup-api-v2-gotchas-and-seogod-map]] — the GET-comments analogue of "an `err` response
  can be silently misread as something else" (there: rate-limit-as-empty; here:
  JSON-malformed-as-rate-limit).
- [[dotnet-run-background-pid-mismatch-and-gitbash-python-path-gotchas]] — sibling gotcha
  about this host's git-bash/Python interaction, different failure mode (path translation,
  not absence).
- [[shared-tmp-curl-output-race-on-orchestration-host]] — same host, same curl-to-file
  pattern; this session independently confirmed the shared-`/tmp` collision risk again while
  grepping stray files from other concurrent sessions during the same review.
