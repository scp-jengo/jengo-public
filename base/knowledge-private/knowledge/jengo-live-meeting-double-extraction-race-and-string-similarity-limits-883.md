# jengo-live-meeting: double-extraction race + why hand-rolled string similarity failed as a dedup fix (task 883)

## The bug

`generateDraftsForTranscript(filename)` in `server.js` was called from two places:
the meeting-end WS handler (fire-and-forget, doesn't await) and a UI "regenerate"
action the drafts viewer auto-triggers when it opens a meeting with no drafts yet.
A host opening the drafts viewer shortly after ending a meeting — before the
fire-and-forget call's LLM round-trip finished and saved — triggered a second,
fully independent extraction for the same transcript. Both calls hit `gpt-4o-mini`
at `temperature: 0`, but wording still drifted slightly between the two runs
("Bespreken van ontwerpproblemen..." vs "Bespreek ontwerpproblemen..."). The
store's dedup was `sha256(type + normalizedTitle)` — an exact-match hash — so the
two paraphrased titles got different ids, both persisted as separate "proposed"
items, and one survived even after the other was explicitly rejected (rejection is
also keyed by id, so it only silenced the one id that got rejected).

## Fix 1 — in-flight-promise map (this is what actually closes the race)

```js
const inFlightDraftGeneration = new Map(); // filename -> Promise<store>

function generateDraftsForTranscript(filename) {
  const inFlight = inFlightDraftGeneration.get(filename);
  if (inFlight) return inFlight;

  const promise = runDraftExtraction(filename).finally(() => {
    inFlightDraftGeneration.delete(filename);
  });
  inFlightDraftGeneration.set(filename, promise);
  return promise;
}
```

A second caller for a filename already being processed gets handed the *same*
promise instead of starting its own LLM call. This is a generally-applicable
pattern for any Node single-process service where a fire-and-forget background
call and a user-triggered "do it now" action can target the same resource key —
cheap, no locking library, no external coordination needed, because Node is
single-threaded and the guard only needs to survive across `await` points within
one process.

## Fix 2 — why NOT a string-similarity threshold

The task suggested "embedding similarity or an LLM pass" for semantic dedup.
Before picking one, I measured two classic, dependency-free string-similarity
metrics (character-bigram Dice coefficient, and word-set Jaccard) against
realistic Dutch meeting-item title pairs — both genuine near-duplicates (the
target) and genuinely-distinct-but-similarly-worded items (the false-positive
risk):

| pair | Dice (bigram) | Jaccard (words) |
|---|---|---|
| "Bespreken van ontwerpproblemen..." / "Bespreek ontwerpproblemen..." (real near-dup) | 0.919 | 0.667 |
| "Herzien van het budget voor Q3" / "Budget voor Q3 herzien" (real near-dup, reordered) | 0.800 | 0.667 |
| "Update de website styling" / "Update de website content" (distinct items) | 0.708 | 0.600 |
| "Plan meeting met team A volgende week" / "...team B volgende maand" (distinct items) | 0.822 | 0.556 |

The reordered real duplicate (0.800 Dice) scored *lower* than a genuinely distinct
pair (0.822 Dice) — there is no single threshold that separates the two classes
cleanly on either metric. A false-positive merge here is worse than the original
bug: it silently drops a real, distinct action item instead of just showing a
visible duplicate. **Don't reach for character-bigram/word-Jaccard similarity as
the actual dedup gate for short natural-language titles** — it's fine as a
"maybe flag for human review" signal, not as an auto-merge decision.

Instead, went with the LLM-pass option: feed the store's existing item titles
(all statuses — proposed, accepted, *and rejected*, so a rejected item can't
resurface via reworded phrasing) into the extraction prompt itself, with an
explicit instruction not to re-propose a semantic match. `mergeDrafts()`'s
exact-hash check stays as an unchanged, free backstop layer underneath.

Caveat: this only helps on a **second, later** call that reads the already-saved
store — it does nothing for two truly concurrent calls (both build their prompt
before either has saved), which is exactly why fix 1 is the one that actually
closes the reported race; fix 2 is defense-in-depth for a deliberate sequential
re-run (a host clicking "Vernieuw ↻" after extraction already completed once).

## Testability note

`server.js` wasn't unit-testable for its OpenAI-calling code paths before this —
`openai` was a module-scoped `const`, invisible outside the file. Exporting the
`openai` client instance itself (alongside the function under test) lets
`node:test` stub `openai.chat.completions.create` by mutating the object's method
directly (`openai.chat.completions.create = async () => ({...})`), with no
mocking library and no dependency injection refactor. Combined with `t.after()`
for restore/cleanup, this is enough to assert both call-count (proves the
concurrency guard) and prompt content (proves the existing-titles context) with a
simulated-latency stub, all without a real API key or network call.

See also: `jengo-live-meeting-triple-sibling-merge-and-dead-variable-trap-task404.md`,
`jengo-live-meeting-same-day-siblings-same-anchor-insertion-conflict-task405.md` for
this repo's other concurrency-adjacent gotchas (those are about PR-merge races, not
runtime races — different failure class, same repo).

## Round-2 review finding (2026-09-02): fix 2's own store-load timing widened a
## different race — reading a store early for one purpose, then still using that
## same stale read as the merge/save target

PR #12 (commit 96d9a8b) implements both fixes above correctly in isolation, but
fix 2 required moving `const store = loadDraftStore(filename)` from *after* the
extraction LLM call (original code) to *before* it, so `existingTitles` could be
computed and fed into the prompt. The merge/save at the end of the function kept
reusing that same pre-call `store` variable — so `saveDraftStore()` at the end
overwrites the file with a snapshot taken before both the extraction call *and*
the existing (task 866) board-classification call, a multi-second window in real
usage.

`handleDraftDecision` (the accept/reject HTTP endpoints) does its own independent
`loadDraftStore` → `decideItem` → `saveDraftStore` cycle on the same file, with
zero coordination with fix 1's in-flight-promise guard (that guard only
deduplicates concurrent calls to `generateDraftsForTranscript` itself). Result: a
host who accepts/rejects a proposed item while a draft-generation run is in
flight for the same meeting gets their decision **silently reverted back to
"proposed"** the moment that run's save fires, because `mergeDrafts()` reuses the
stale item objects from the early snapshot for anything not newly proposed.

Live-verified with a throwaway `node:test` (not committed): seed one proposed
item → start `generateDraftsForTranscript` with an 80ms-delayed stubbed
extraction → 20ms in, simulate the accept endpoint's load/decide/save on the same
file → await the extraction → re-read the file. Final status came back
`proposed`, not `accepted`.

**Generalizable pattern**: when a fix needs to read a piece of mutable, disk/DB-
persisted state *earlier* in an async function than it used to (to feed a new
input into a slow call, e.g. an LLM prompt), check every other place that reads
*and writes* that same state — moving the read earlier doesn't just make that one
read stale, it can turn what used to be an almost-instant load-to-save window
(safe from real-world races) into one spanning the full duration of every
`await` between the new earlier read and the eventual save. If a separate,
independently-triggered code path can read-modify-write the same resource with
no shared lock, the load-early change silently reintroduces a lost-update race,
even though the new code's own comment can read as a reasoned, deliberate
safety argument ("safe because X already serializes...") — that argument needs
to name the *specific* mechanism (here: the in-flight map) and confirm it
*actually covers every writer*, not just the one call path the fix's author was
focused on. The safe fix is usually to keep the early read only for the new,
narrow purpose (a value that's fine to be briefly stale) and re-read fresh
immediately before the merge/save that must not clobber a concurrent write.

Flagged CHANGES REQUESTED on PR #12; not yet fixed as of this writing. See
`review-child-id-not-scoped-to-parent-idor-562.md` and the many
`review-*-stale-*`/`review-*-race-*`-shaped findings in the reviewer protocol for
the same family of bug (a correctness claim about concurrency safety that
doesn't hold once traced against every real writer, not just the one the fix's
author was looking at).

## Round-2 fix (2026-09-02, commit d91de33): shipped exactly the reviewer's
## suggested fix direction — split the early read from the write-time read

Applied the review's own prescription verbatim: kept the pre-extraction
`loadDraftStore` call only to compute `existingTitles` for the prompt (safe to
be briefly stale), and added a second, fresh `loadDraftStore` call right before
`mergeDrafts`/`saveDraftStore`, placed *after* both the extraction call and the
board-classification call so neither sits inside the load-to-save window anymore.
This restores the near-instant synchronous merge/save window `runDraftExtraction`
had before task 883 touched it at all.

Added a regression test reproducing the reviewer's own throwaway race test as a
permanent one: seed one proposed item, start `generateDraftsForTranscript` with
a 40ms-delayed stubbed extraction, 15ms in simulate `handleDraftDecision`'s own
load→`decideItem`→save cycle directly against the store JSON file (no need to
stub `fileDraftTask` — a *reject* decision skips that branch entirely), await
the extraction, re-read the file, assert the decision survived. This is a
reusable pattern for testing "does a slow async function's own save clobber a
concurrent unguarded writer" without needing to export or mock the writer's own
route handler — go straight to the on-disk JSON contract both sides share.

Verified: 60/60 unit tests (1 new), 6/6 Playwright e2e, `node -c server.js`
clean. Pushed to the same PR #12 branch (no new PR), task moved back to
`review`.

**Reusable takeaway**: when a review finds a "moved a read earlier, widened the
write-clobber window" bug, the fix is almost always this same shape — split into
two reads: one early/narrow-purpose read that's allowed to be stale, and one
fresh read scoped as tightly as possible around the actual write, after every
slow intervening `await`. Don't try to make a single read serve both purposes
"safely" with a coordination argument (the original bug was exactly that kind of
argument, and it was wrong) — the two-read split sidesteps the coordination
problem entirely instead of trying to solve it.

## Round-3 review finding (2026-09-02, commit 5e6c11e): the round-2 fix only
## closed the race in one direction — `handleDraftDecision`'s own accept path
## has the identical bug, just triggered by a different `await`

The round-2 fix correctly stopped `runDraftExtraction`'s save from clobbering a
concurrent `handleDraftDecision` write. It did nothing for the reverse
direction: `handleDraftDecision`'s **accept** branch (`server.js:1268-1301`)
loads the store once at the top, then `await`s `fileDraftTask(...)` — a real
network call (filing to ClickUp or JengoWork) that can take anywhere from tens
of milliseconds to a few seconds — and only *after* that resolves does it call
`decideItem(store, ...)` and `saveDraftStore(filename, result.store)`, still
against the *original*, pre-await `store` object. Exactly the same
lost-update shape as the round-1 bug, just with `fileDraftTask`'s network
`await` playing the role `runDraftExtraction`'s LLM/classification calls
played before. If a draft-extraction run (or another decision) merges/saves
new data into the same file during that window, the accept path's own
stale-snapshot save silently erases it.

The **reject** branch is unaffected — it never enters the
`if (decision === 'accepted' && item.status === 'proposed')` block that calls
`fileDraftTask`, so there's no `await` between its load and its save (this is
exactly why the round-2 regression test, which used a reject to simulate the
concurrent decision, never caught this — it tested the one branch that was
never broken).

Live-verified with a throwaway `node:test` (not committed) mirroring
`handleDraftDecision`'s exact accept sequence: seed one proposed item, run
"accept" with a 40ms simulated `fileDraftTask` delay between load and
decide+save, land a simulated extraction merge (fresh-load → `mergeDrafts` →
save) at the 15ms mark. Final store was missing the extraction's new item —
the accept's later save silently overwrote it.

**Generalizable pattern (extends the round-2 takeaway above)**: fixing a
stale-snapshot race in ONE writer of a shared resource does not imply the
OTHER independent writer(s) of that same resource are safe — grep for every
`load*Store`/`load*State`-style call site (see the "loadDraftStore(\|
saveDraftStore(" grep this review ran: exactly 2 read-then-later-write sites
existed in `server.js`, one fixed in round 2, the other still open in round
3), and check each one individually for its own `await` gap between load and
save, however that gap is caused (an LLM call, a classification call, a
network filing call — the specific slow operation doesn't matter, only
whether *any* `await` separates the load from the save that reuses it). A
sibling endpoint "looks the same shape" is not proof it's equally safe if the
async operation sitting inside its own load-to-save window is different code
with its own timing.

Flagged CHANGES REQUESTED on PR #12 (round 3); not yet fixed as of this
writing. Fix direction posted on the PR: re-load fresh immediately before
`decideItem`/`saveDraftStore` in the accept branch too, same two-read split
as round 2 (keep the line-1268 read for `findItem`/`item.status`/
`store.targetBoard`, used to build the `fileDraftTask` call itself; add a
second fresh read right before the final decide+save).

## Round-3 fix shipped (2026-09-02, commit 4d4a3b4)

Applied exactly the posted fix direction. The implementation was found already
complete but uncommitted in the task's own worktree when this TODO dispatch
picked the task back up (someone — likely an interrupted prior session — had
already written both the fix and its regression test, matching the review
comment's prescription verbatim, but never ran `git commit`/`git push`). Two
liveness checks (byte-identical file hashes 8 seconds apart, no matching
`node --test`/npm process in `tasklist`) confirmed it was stale/abandoned
rather than a concurrent session mid-edit, so it was verified and shipped
as-is rather than rewritten from scratch. 61/61 unit tests pass (the 1 new
regression test mirrors the round-3 review's own throwaway repro), 6/6
Playwright e2e pass. Pushed to the same PR #12 branch, task moved back to
`review`.

All three read-then-later-write call sites on the draft store in `server.js`
(`runDraftExtraction`'s merge/save, and both branches of
`handleDraftDecision`) are now covered by the early/late read split. The
reject branch never needed it (no `await` between its load and save).
