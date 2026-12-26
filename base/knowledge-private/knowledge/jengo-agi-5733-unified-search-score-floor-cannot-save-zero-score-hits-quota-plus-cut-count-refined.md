# Unified search 5733: a score floor cannot keep a zero-score hit visible in a busy query; reserve slots and report the cut

Task 5733 (JengoWork board 1, refinement, 2026-10-17). Code: jengo-agi `Services/UnifiedSearch/` (task 4175, PR #281). Refined, conf 72, value 13 / effort 5 / urgency 3 / risk 12.

## The defect, confirmed in the code (not only from the ticket's probe)

- `RelevanceScorer.Score` looks only at title and snippet. A JengoMail hit that IMAP matched in the body has the word in neither subject nor ~250-char preview, so it scores 0.
- `UnifiedSearchService.Merge` orders by relevance and does `Take(limit)`. 20+ stronger hits from Work or Meet push it out.
- `SourceStatus.Count` is the number the source *returned* (after the per-source `Take(limit)`, before the merge), and `Complete` only looks at source states. So mail says "5 hits, ok, complete" while none are shown. The doc's "Known gaps" already described it and named this task.

## Why the first option in the ticket (minimum relevance for any confirmed hit) cannot work

A one-word title match scores 0.5 (title) + 0.35 (text) + 0.15 (phrase-in-title) = 1.0. Work only keeps a task when every query word is in id+name+description, so even its weakest hit scores >= 0.35. A floor below 0.35 therefore loses to every Work hit; a floor high enough to win would outrank exact title matches. It only reorders among weak hits. When a merge saturates at the top of a 0..1 scale, visibility of a low-scored class needs a quota (reserved slots), not a score tweak. Worth checking this arithmetic before accepting any "give unscored things a small bonus" design.

## What the spec says (decision left open for the owner, default chosen)

- B + C as default: reserve about 10% of the limit per system that returned hits (2 at limit 20, at least 1, at most half the list in total), filled with that system's own best hits; list stays sorted by relevance. Plus `shown` and `cut` per `sources[]` entry (additive; `count` keeps its meaning) and a `detail` note when cut > 0. `since` drops and duplicates are not "cut".
- "C only" (report, no reserved slots) is the one-word override. The Done-when of the ticket is already met by C alone, so B is a product call about visibility.
- Only `/api/search`, the MCP `search_jengo` passthrough and tests read `sources[]` (grep of origin/develop), so extra fields are safe.

## Process notes from this session

- `skills/clickup-refinement.md` is ~720 KB: `Read` refuses it whole and even `limit=120` exceeds the token cap because lines are very long. Grep `^#{1,3} ` for the phase headings and read 30-60 line slices.
- One PUT with description + value + effort + urgency + risk + intent_confidence did NOT auto-advance backlog -> refined (same as 3054); the explicit status PUT was needed and worked with no gate. Read the status off the PUT response, as the prompt says.
- The description hard cap is 2485: the first two drafts were 2546 and 2499. Check length in the payload-building script and fail before the PUT.
- Local `<jengo-root>-agi` was not used; everything was read with `git show origin/develop:<path>` after a fetch.

Related: [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]], [[refinement-decision-proposal-not-bare-diagnosis-1573]].
