# Moving a hand-built channel path onto a shared contract mapper: find the guards no test pins before promising "behaviour unchanged"

Task 5469 (Jengo Assistant Gateway, board 78), refinement pass 2026-10-13. Follow-up to 4197 (v1 contract, PR #4) and 5120 (Alexa adapter, merged).

## Trigger
A ticket says "move X onto the shared mapping, keep every existing behaviour and test". "All existing tests pass" is the usual
Done-when, and it is a weak proof: the hand-built path often carries platform guards that nobody ever tested, and the shared
mapper (written for the general case) does not have them.

## What the check found (AlexaSkill vs the v1 SpeechBuilder/ResponseMapper)
- `SafeSpeech`: empty answer becomes "OK.", control characters become spaces, 6000-char cap (Alexa rejects outputSpeech over 8000).
- `IsPlainSpeak`: AGI's SSML is used only as one `<speak>` document, no `<audio` tag, and only when nothing was appended.
- Card trigger is "any NON-proposed outcome or approval required". `actions[]` in the v1 answer also lists merely proposed
  actions, so a naive `actions.Count > 0` shows a card where there was none.
- Existing tests assert the legacy metadata keys (`source`, `locale`, `intent`, `correlation_id`, `previous_correlation_id`), so
  the mapper's `gw.*` keys must be additive, not a replacement.
- The v1 `SpeechBuilder` has none of the guards: no cap, no audio ban, empty text stays empty (an empty `PlainText` makes Alexa
  answer "problem with the skill's response").
- Proof the guards were unpinned: `git grep -i "ssml\|<audio\|6000"` over the Alexa tests and docs returned zero hits.

## Method (reusable)
1. List every private helper in the path being replaced (SafeSpeech, IsPlainSpeak, Clean, ...).
2. For each, grep the tests for its observable (a limit number, a tag name, a fallback string). Zero hits = unpinned behaviour.
3. Put one pinning test per unpinned guard into the Done-when, written against the OLD code first, then the swap.
4. Decide where each guard lives. A platform limit that the shared contract lacks stays channel-side in one small named step;
   pushing it into the shared mapper changes the contract for every other channel and needs its own contract change.
5. State your reading of ambiguous Done-when wording ("no longer sanitizes speech itself") in the comment and let it lower
   intent_confidence instead of hiding it (72 here).

## Handling a still-open predecessor PR
PR #4 was open (task 4197 in `review`, mergeable). Per the refinement prompt rule: name it as `HARD PREDECESSOR` and as the first
Done-when checkbox and still go to `refined`; an open predecessor alone is not a `needs input` reason.

## Tooling notes from this session
- The refinement skill file is 722 KB; the Read tool refuses it (256 KB cap). Use `grep -n "^## \|^### "` and `sed -n a,bp`.
- Default `GH_TOKEN` is <ambient-account>, so `gh pr list --repo <github-org>/...` says "Could not resolve to a Repository". Use the
  `git credential fill` recipe in `jengo-cloud-workspace-4799-blocked-on-4798-no-kit-before-readiness-check-plus-<github-org>-token-via-git-credential-fill.md`.
- JengoWork returned HTTP 429 with no Retry-After header on the first calls; a retry about a minute later worked.
- Bash tool: `python C:\path\x.py` loses its backslashes; use forward slashes (`C:/projects/...`).
- A 5-field refinement PUT (description, value, effort, urgency, risk, intent_confidence) did NOT auto-advance to `refined`
  (response status stayed `backlog`); one explicit status PUT after the confidence comment did. Same as
  `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`.
- Description budget: the first 3354-char draft needed five trim passes to reach the 2485 cap. Budget per section up front
  (Done-when and Technical notes are what bloat).

Related: `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`, `refinement-migration-ticket-references-code-that-was-never-built.md`.
