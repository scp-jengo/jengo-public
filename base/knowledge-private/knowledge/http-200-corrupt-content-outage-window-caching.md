# HTTP 200 + plausible Content-Type is not proof of valid content

## Pattern

During task 869eapr6h (a client Insights category cover photos), a live re-check
reported "23/23 category photo URLs return 200" — but 3 of them were actually
serving an HTML "server restarting, one moment please..." interstitial page,
saved to disk with `Content-Type: image/jpeg` (or `image/webp`) and a
`Last-Modified` timestamp matching exactly when an unrelated deploy-outage
incident (869ebnywb, IIS app pool down/restarting) was in progress.

Root cause: a remediation script fetched each category's fallback "hero image"
over HTTP to copy it into place. For 3 categories, that fetch landed during the
app-pool-restart window and got IIS's transient holding page instead of the
real image — but the script didn't validate the response body, so it wrote the
HTML bytes to disk and recorded a normal-looking DB row (right file size in the
ballpark, a plausible caption, a valid-looking `Content-Type` header on serve).
A plain `curl -o /dev/null -w "%{http_code}"` check, or even a `HEAD` request
checking `Content-Type`, reports this as a healthy 200 image. Only reading the
actual body bytes (magic-number check: `\xff\xd8\xff` for JPEG, `RIFF` for
WebP, etc.) reveals the corruption.

Notably, the browsers' own `<img onerror>` handler *did* catch this (onerror
fires on undecodable content, not just network/404 failures) — so the
already-shipped "Photo missing" placeholder UI silently masked the corruption
from casual visual QA. The bug was only findable by checking bytes, not by
looking at the rendered page.

## Why this matters

Any verification step that trusts "curl returned 200" (or even 200 +
Content-Type) for **binary/media assets** specifically is verifying the wrong
layer. This is a narrower, more insidious case than the already-documented
[[a client-qa-verification-dns-unresolvable-false-bounce]] (an *environment*
false-negative) — this is a **false positive**: the check says healthy, the
asset is actually broken, and a graceful UI fallback can hide it further.

## How to apply

For any live-verification task involving images/media (photo restoration,
upload pipeline fixes, CDN cache checks), don't stop at HTTP status + headers.
Fetch enough of the body to check the file's magic-number signature against
its claimed `Content-Type`/extension before reporting a URL as "confirmed
working." A quick Python snippet reading the first ~16 bytes and comparing
against known magic numbers (JPEG `\xff\xd8\xff`, PNG `\x89PNG`, GIF
`GIF8[79]a`, WebP `RIFF`) is enough — no need for a full image-decode library.

Also worth remembering operationally: a deploy/app-pool-restart window is a
live hazard for any script that "fixes" missing files by re-fetching them over
HTTP from the same site that's mid-restart — such a script should validate the
response (status + magic bytes) before treating a copy as successful, or it
will silently manufacture exactly this kind of corrupted-but-200 state.

Related: [[a client-qa-verification-dns-unresolvable-false-bounce]],
[[jengoagi-orchestrator-requeues-already-shipped-tasks]].
