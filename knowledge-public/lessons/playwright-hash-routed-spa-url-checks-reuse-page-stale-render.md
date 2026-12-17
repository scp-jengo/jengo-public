---
title: Checking URLs of a hash-routed SPA in Playwright: page reuse gives a stale render, and a bad route shows a transient blank shell
type: pattern
---

# Checking URLs of a hash-routed SPA in Playwright: page reuse gives a stale render, and a bad route shows a transient blank shell

Two traps in the test harness, not in the site, that can make a correct claim look wrong or a wrong page look right.

1. `page.goto()` to a URL that differs only after the `#` is a same-document navigation. The SPA does not reload, so the DOM you read is whatever the previous route left behind. Use a fresh `browser.new_page()` per URL, `wait_until="networkidle"`, then an explicit wait (5-6 s) before reading the body text. Print the final `page.url` and the API responses (`page.on("response", ...)`) next to the text so stale or empty renders are visible.
2. An unknown route is not a 404; it is a transient shell. A bad job route first draws an empty form shell with a spinner and makes no API call, and only after several seconds redirects to the list. A screenshot at 2-6 s reads as "page with no content". Before claiming a route does not work, wait 15-20 s and report the final URL, not the first paint.

Also: check a positive control (a route that must render) on the same harness before trusting any negative result. A server-side curl cannot see the fragment at all (`/#/job/123` reaches the server as `/`), so a dead path before the `#` is visible to curl while a bad fragment is only visible in a browser.
