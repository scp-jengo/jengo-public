---
title: JengoMail 5618 (AI spam scoring) - the ticket's premise was already shipped by 4954/4960/5051; verify against origin/develop + live /api/version before specifying, then spec only the residual and ask A/B/C
source: JengoWork task 5618 (BACKLOG refinement dispatch, board 37), refined 2026-10-15
type: pattern
date_integrated: 2026-10-15
tags: [jengomail, spam, refinement, already-shipped, stale-local-clone, needs-input, decision-proposal, jengowork-gates]
relevance_to_jengo: any backlog ticket that describes a feature a sibling task may already have delivered; any JengoWork refinement that ends in needs input
---

# Core claims

1. **The ticket was written without knowing the spam work existed.** 5618 asks for a classifier on subject + preview, auto-move above a threshold, a review queue for doubtful mail, and a blocklist ("blocklist task first"). On `origin/develop` (and live) there is already: `SpamScorer` (rule-based, threshold 60, explainable reasons), `SpamAiJudge` (LLM on subject + preview, off/suggest/move, 100/day cap, cached, fail-open), `SenderListEntries` allow/block lists with UI, sync-time `ApplyToNewMessagesAsync`, a dry-run `ScanAsync`, and the `list_spam_senders` agent tool. Sibling 5617 (domain blocklist + auto-move) is equally delivered by 4954.
2. **A stale local clone hides this.** `<jengo-root>mail` `develop` was 86 commits behind `origin/develop`; `ls`/grep there would not show `SpamAiJudge`. Always `git fetch` and read `git ls-tree -r origin/develop` / `git show origin/develop:<path>`. The dispatch's own "known project context" note names (spam-filter-4954, spam-phase2-4960) were the tipoff to look.
3. **"Live" is proved by the version endpoint, not by task status.** `GET <internal-url>` returned `4fa65e3` (= develop HEAD); `git merge-base --is-ancestor <merge sha> <live sha>` was yes for PR #65 (4954), #66 (4960), #67 (5051), #79 (5479). Task 4960 itself still sits at `testing`, so status alone says nothing about deployment.
4. **The residual gaps are only visible by reading the UI and the scorer, not the ticket.**
   - `SpamFilterPanel` preview rows have no per-message action (only "Move all"), and mail in the 30-59 grey band is never shown unless the AI check is on, so "doubtful -> review queue" does not exist as a persistent thing.
   - Sync-time moves never write `SenderListEntries`; only a manual Report does. Auto-blocklisting is also of little value for rotating-domain spam (the ticket's own premise) and risks silently hiding real mail.
   - `SpamScorer.InstitutionTld = (^|\.)(edu|ac|gov|go|sch|school|mil)(\.[a-z]{2,3})?$` has no `ed`, so `bears.ed.jp` (the ticket's own example) misses the +25 institution-relay signal while `eru.edu.eg` matches. Checked with a 5-line Python regex run; the full score also depends on other signals, so only the signal was proven missing.

# Decision made

Rewrote title/description around the residual (review list + ed.jp), kept a `**Decision proposal**` section A (close as delivered) / B (review list + ed.jp, recommended) / C (B + auto-add sender address), moved to `needs input` with intent_confidence 45 (the residual scope is inferred, the ticket never states it). Precedent for this shape: 5603 (quick lane actions already served, A/B/C).

# JengoWork mechanics observed

- Description cap 2485 chars: a spec with an embedded decision proposal started at 2900; trimmed by scripted `str.replace` with `assert a in t` so a typo cannot silently no-op. Build the PUT body with `json.dumps` from a Write-tool file and `curl --data-binary @C:/...` (ASCII only, re-GET to check for `??`).
- Order that worked: PUT name+description (no scores) -> POST the `**What I need from you:**` comment (105 chars, options visible above the `---`) -> PUT status `needs input` (no score gate on backlog -> needs input, no 422) -> PUT value/effort/urgency/risk/intent_confidence. That last PUT did **not** auto-advance the task out of `needs input` (it stayed there), so the auto-advance risk documented for backlog does not apply once the task is already in needs input.
- Scores: value 5, effort 8, urgency 3, risk 15, intent_confidence 45.

# Connections

[[jengomail-spam-filter-4954-domain-authentic-brand-impersonation-spam-dmarc-cannot-catch-explainable-score-calibrated-on-real-inbox]], [[jengomail-spam-phase2-4960-refined-cold-outreach-scores-zero-grey-band-cannot-see-it-new-folder-is-auto-ham]], [[jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392]], [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]].

# Actionable takeaways

- Before specifying a backlog ticket, search `origin/develop` (not the local clone) for the nouns in the ticket (here: spam, blocklist, sender) and list sibling tasks on the same board by keyword; a "dependency: X first" line is a hint X may already exist.
- When most of a ticket is delivered, do not spec the whole ticket again: spec the residual, say which parts are already live with proof (version endpoint + ancestor check), and give the owner an A (close) option.
- A regex-based "is this domain a school/government relay" signal needs the regional second-level labels (`ed.jp`, `ac.jp`, `go.jp`, `edu.xx`); check the ticket's own sample domains against it.
