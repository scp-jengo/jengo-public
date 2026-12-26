# Jengo Listings 5910 - green-on-green course download button; live learn template is AHEAD of git (2026-10-19)

Refinement of "Download button has green text on green background" (meeting IJ8QZX ticket). Ended `refined`, ic 92, V13 / E5 / U21 / R4.

## Root cause (reproduced live with Playwright)
`<internal-url>` -> `a.dl-btn` computed color = background = rgb(26,122,70) (`--green-700`).
`.learn-body a{color:var(--green-700)}` (specificity 0,1,1) beats `.dl-btn{color:#fff}` (0,1,0). Hover already works because
`.dl-btn:hover` is (0,2,0). Fix is `.learn-body a.dl-btn,.learn-body a.dl-btn:hover{color:#fff}`; white on #1a7a46 is 5.4:1 (AA).
General rule: any button-styled `<a>` that lives inside a container with a blanket `container a{color:...}` link rule needs a
`container a.btn` selector, a lone `.btn` class loses.

## Things that are not obvious
- The button is on learn page 2 (the course is paginated: `/learn/`, `/learn/2/` ... 8 pages; `/learn/9/` and up just repeat the last page).
  Page 1 has no button, so a grep of the base URL finds nothing. Wording is "Download Jengo workspace starter (zip)", not "Starter Kit".
- The LIVE plugin template is ahead of git: `.dl-btn`, the session sidebar (`.toc-session-link`), the page-nav (`.pn-btn`) CSS and the
  Quick Start course content exist only on the test server
  (`C:/stores/a client project-wp/wp-content/plugins/jengo-listings/templates/`), not in `main` or `develop`
  (checked with `git grep dl-btn` on both). `deploy.py` step 9 uploads the repo plugin over it, so a naive deploy of a CSS fix
  would regress the live page. Spec therefore says: copy the live template into the branch first, then fix, then deploy.
  Opposite direction of [[jengo-listings-5369-wp-localize-script-stringifies-geo-false-test-site-plugin-and-service-lag-develop]]
  (there the test site lagged develop).
- The creation pipeline had pre-filled V13/E3/U21/IC95; effort went to 5 (drift sync) and IC to 92, said so in the comment.
- Machine check for any CSS-colour ticket: Playwright `getComputedStyle(el).color` vs `.backgroundColor` on the live URL, before and after.

## Environment trap hit
- C: on the orchestration host was at 100% (1.7 MB free) during this session. A `git clone --depth 1` of jengo-knowledge-private
  (856 knowledge files, big tree) half-checked-out and failed ("unable to write file ... .pyc", 8450 staged deletions in the scratch clone).
  Remove the scratch clone first; push knowledge with plumbing (temp index on origin/main + `commit-tree` + `push`) instead of cloning.
