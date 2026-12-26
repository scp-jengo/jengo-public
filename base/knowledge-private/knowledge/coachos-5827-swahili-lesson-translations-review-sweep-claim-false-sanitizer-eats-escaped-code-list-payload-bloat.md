# Coach OS 5827 review: a bilingual-content migration verified against its source - the "0 left" sweep claim was false, the sanitizer eats escaped sample code, and a translated body in a list endpoint bloats it 70x

Task 5827 (board 8, 2026-10-18), REVIEW dispatch, verdict CHANGES REQUESTED, review_confidence 58. No PR existed: the implementer committed 7bb87d9 (inhoudHtml language variant for lessons) straight to develop, tagged and deployed v1.1.20, and wrote 111 Swahili lesson variants through `PUT /api/cursussen/lessen/{id}/vertalingen`. I reviewed the commit plus the live data.

## How to verify a content migration without trusting its own sweep
- Source of truth was reachable publicly: `<internal-url>{slug}` (lesson list) and `/api/courses/{slug}/{lessonSlug}` (fields `content`, `simpleExplanation`, `deepExplanation`, `challenge`, `summary`). Bilingual markup = `div.en-content` / `div.sw-content` wrappers inside flat HTML; some HTML lessons (30 of 45) only have inline Swahili glosses, no wrappers.
- Live read: authenticate through the app's own API with the vault tenant coach login (see vault), then read the course, lesson list and single-lesson endpoints.
- Cheap, strong checks (all with BeautifulSoup): token recall of source sw text in the stored sw variant (was 1.0 for all 111), heading-count parity against the source wrappers (exact, Python +4 added section labels), and a residue scan of the English text.

## The sweep claim was wrong
Evidence said "lexicon sweep: 0 Swahili prose left in all 182 EN lessons". A lexicon built only from tokens that never occur in any English text is blind to shared sample text, and a pure function-word scan finds glosses it misses. Scanning VISIBLE text only (drop pre/code/textarea/script/style) with two independent detectors found leftovers in 17 of 45 HTML lessons (e.g. "(tag ya kufungua)", "Usiweke block ndani ya inline.") and CSS lesson 46 ("Hongera! Umekamilisha kozi ya CSS."). Python, JavaScript and the rest of CSS were clean. Lesson: any "zero left" claim is a claim to re-run with a second detector on the right surface (visible prose), not code samples.

## SaneerHtml rewrites escaped sample code
`CursusEndpoints.SaneerHtml` strips `\son\w+\s*=...` with a regex over the raw string, so it also matches inside HTML-escaped sample code (`&lt;button onclick="saveName()"&gt;`). HTML lesson 44 lost 6 onclick attributes, so its demo code no longer works (the script defines saveName() but nothing calls it). Proved with a throwaway xUnit probe. Any lesson that teaches events hits this. Fix direction: strip handlers only inside real tags, not in escaped text.

## Translated body in the list endpoint
`GET /api/cursussen/{id}` returns `vertalingen = LeesLesVertalingen(l.VertalingenJson)` for every lesson. Once VertalingenJson carries a full `inhoudHtml`, that endpoint ships every lesson's whole Swahili body: CSS course 388 KB raw / 81 KB gzipped (was about 5 KB), Python 131 KB, HTML 150 KB. The viewer only needs it from the single-lesson GET. When adding a heavy field to a DTO that already rides along in list responses, check every endpoint that serializes that DTO.

## Smaller findings
- `p.Value with { ... }` in the PUT throws NullReferenceException (500) for `{"sw":null}` (probe-confirmed). Old code stored the null.
- 258 existing tests pass, none cover the new field (grep of test sources).
- Lesson editor `wijzigVertaling` spreads `...vertalingen[taal]`, so a title edit keeps inhoudHtml: the round-trip worry from the refinement was fine after the DTO change.
- PAT scrub claim verified: the remote URL now only has the username `<ci-account>`, no token.

Related: [[coachos-bundles-5829-refined-no-rules-open-rule-and-group-access-put-replace-all-trap]], [[coachos-a client project-tenant-4819-already-provisioned-kb-empty-import-via-website-crawler-embed-trigger]].
