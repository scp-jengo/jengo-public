---
title: A ticket that says "match whole words (or word starts)" names two rules that give opposite answers on its own example - check the existing tests for inflection reliance before picking one
source: JengoWork task 4050 (jengo-live-meeting, Ask Jengo matchItems LIKE substring bug), refinement 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [refinement, text-matching, tokenization, unicode, sqlite, jengo-live-meeting, dutch, javascript]
relevance_to_jengo: keyword matching over Dutch+English text comes up in every Jengo product that searches user content (meetings, tasks, mail); the same three traps recur each time a substring match gets tightened
---

# "Whole word (or word start)" is not one rule

## What the ticket said
Task 4050: `matchItems()` in `lib/ask.js` matched question words with SQL `LIKE '%word%'`, so "bread"
pulled in "breadcrumbs" and defeated Ask Jengo's honest empty state. Proposed fix: "match whole words
(or word starts), the way speakersIn() already does with a word-boundary match".

## Why that sentence cannot be implemented as written
- **Prefix ("word starts") does not fix the ticket's own example**: "bread" IS a prefix of
  "breadcrumbs". The bug would survive untouched.
- **Strict whole-word breaks an existing green test**: `'what did we decide about the launch'`
  must still return "Beta launches end of October" (test/ask.test.js). "launch" != "launches".
- The rule that satisfies both is **whole word OR word + a short inflection suffix**
  (s, es, en, e, d, ed, ing - covering English and Dutch plurals/verb forms). "launches" =
  launch+es passes; "breadcrumbs" = bread+"crumbs" fails.

Check: grep the existing tests for every query string fed to the function and list which item
words they rely on. That list decides the rule; the ticket's prose does not.

## Measured on the live library (190 items, read-only sqlite3 `file:...?mode=ro` URI)
| word | LIKE | whole+suffix | prefix |
|------|-----:|-------------:|-------:|
| bread | 1 (breadcrumbs) | 0 | 1 |
| sign | 8 (all "design") | 0 | 1 |
| doc | 7 | 0 | 5 |
| test | 9 ("Testament") | 5 | 7 |
| taak | 3 ("taakstructuur") | 1 | 3 |
| mail | 2 ("email") | 0 | 0 |

Two honest trade-offs to state in the spec, not hide:
- **Dutch compounds are lexically identical to English compound noise.** "taak" in "taakstructuur"
  is exactly the shape of "bread" in "breadcrumbs"; no word-level rule keeps one and drops the
  other. Once the ticket requires bread/breadcrumbs to fail, Dutch compound hits go too.
- "mail" stops finding "email". Accepted narrowing; name it in the confidence comment.

## Three implementation traps in the same file
1. **SQLite `LOWER()` and `LIKE` are ASCII-only.** A LIKE prefilter silently drops "Café" for
   query "cafe", so a JS post-filter can never rescue it. For a small table (hundreds of rows)
   drop the SQL text filter entirely and filter in JS after NFD + strip `\p{M}` + toLowerCase.
2. **JS `\b` is ASCII-only even with the `u` flag.** Verified: `/\bEric\b/u.test('vraag aan Eric')`
   is true, the same with "Éric" is false, `/(?<![\p{L}\p{N}])Éric(?![\p{L}\p{N}])/u` is true.
   `speakersIn()` in the same file uses `\b` and so never recognises a first name that starts
   with an accented letter - filed as its own board 6 task (see reflection log 2026-09-24).
   Never "copy the way speakersIn does it"; reuse the question-side split regex
   (`[^\p{L}\p{N}'’-]+`) on both sides so tokenisation is identical.
3. **The ticket claimed "keep accent-folding"** but the item side never had any; only the
   transcript FTS index (`unicode61 remove_diacritics 2`) does. Verify a "keep X" claim by
   grepping for X before writing "keep X" into Done-when; here it became "add X" with a note.

## Also observed
- A `PUT /task/{id}` carrying name + description + value + effort + intent_confidence together
  auto-advanced backlog -> refined on board 6 (response body already `refined`). This contradicts
  the 3035/3054 observation that a 4th field blocks the auto-advance. The rule stands: read
  `.status.status` off the PUT response, never assume either way.

## Related
- jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md
- jengo-live-meeting-semantic-ask-3549-prove-resumable-paid-backfill-with-send-log-and-midflight-kill.md (where 4050 was found)
- jengo-live-meeting-local-checkout-behind-origin-hides-recently-merged-files-3049.md (local clone on master, 77 behind develop; read via `git show origin/develop:path`)
