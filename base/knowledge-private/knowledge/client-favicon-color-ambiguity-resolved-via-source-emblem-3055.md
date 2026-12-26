---
title: Self-contradictory meeting-filed task text (yellow vs blue) resolved by opening the cited source asset directly, not by textual majority vote
source: task 3055 (a client Insights, JengoWork board 2), PR #1363
type: discovery
date_integrated: 2026-09-09
tags: [review, meeting-filed-tasks, i18n-adjacent, attachment-download, design-ambiguity]
relevance_to_jengo: any board where tasks are auto-filed from a meeting transcript ("filed by Jengo") can carry an internal factual contradiction the filer never caught; this is a cheap, decisive way to resolve one when a source asset is cited
---

# Favicon color ambiguity resolved by opening a third party's actual emblem art

## Core Claims

1. Task 3055's own description contradicted itself on the one fact that mattered: the
   title said "B symbol must be blue on white (currently blue on blue)", the first
   description paragraph said "yellow-on-yellow ... switch to the yellow-on-white
   variant", the very next paragraph (the one naming the actual attached asset files)
   said "use whichever variant gives a legible **blue**-on-white result", and the
   "Done when" line said "yellow symbol on white". Two votes each way, from the same
   filer, in the same task.
2. Cross-checking the live site didn't resolve it either — the actual live favicon was
   gold-on-navy (`#E8C868` on `#080D16`), which doesn't cleanly match either "blue on
   blue" or "yellow on yellow".
3. The implementer (a prior session) picked blue and documented the reasoning as a
   judgment call (title + the asset-naming paragraph both said blue). That's a
   reasonable inference from text alone, but still a guess.
4. This review session fetched the actual cited source asset — a third party's "BCC emblem.zip"
   (attachment 705 on sibling task 3053) via the download endpoint documented in
   `jengowork-attachment-download-url-not-under-items-prefix-3053.md`
   (`GET /api/attachments/{id}`, flat, no `/items/{itemId}/` prefix) — and opened both
   PNGs directly with the Read tool. In BOTH the color and "negative" crest variants,
   the large "B" monogram/watermark shape is unambiguously navy/dark blue. Gold/yellow
   in the artwork is used only for accent trim (the shield border, the "INSIGHTS"
   wordmark, the "BCC" text) — never for the B itself. This settles the question with
   hard evidence, not a vote count: blue was correct.

## Key Concepts

- **Textual-majority-vote is not verification.** Counting how many paragraphs say
  "blue" vs "yellow" in a self-contradictory task description tells you what the filer
  typed, not what the meeting actually decided. It's a reasonable tie-breaker when
  nothing better is available, but it's still a guess dressed up as an inference.
- **A cited source asset outranks the task's own prose entirely** when the prose is
  internally inconsistent about a visual/factual attribute the asset actually encodes
  (color, shape, exact wording). If the task names a specific attached file as the
  source of truth, fetching and looking at it directly is usually cheap (one API call
  + Read tool) and turns a guess into a fact.
- Likely root cause of the contradiction: this task was filed by an earlier Jengo
  session transcribing a live meeting (source: meeting WXKXF0). "Blauw" (blue) and
  "geel" (yellow) are both short, easily-confused/mistyped words in fast paraphrasing
  or Dutch-to-English transcription — this is a plausible, recurring failure mode for
  any board that auto-files tasks from meeting audio, not a one-off typo.

## Implications for Jengo

- When refining or reviewing a meeting-filed task whose text disagrees with itself on
  a color/size/direction/exact-wording attribute, and the task cites a specific
  attached source asset, fetch that asset before either trusting or overriding the
  implementer's textual judgment call. It's usually cheap and it's decisive.
- This reuses (and re-confirms) the JengoWork attachment-download endpoint shape from
  `jengowork-attachment-download-url-not-under-items-prefix-3053.md` — the wrong
  guesses (`/api/items/{itemId}/attachments/{id}`, `/api/items/{itemId}/attachments/{id}/file`,
  `/api/v2/attachment/{id}`) all still silently 200 with the SPA shell on this host;
  only the flat `/api/attachments/{id}` route returns the real file.
- Don't let "the implementer already made a documented, reasonable judgment call" be
  the end of the review's due diligence when a strictly better source of truth (the
  actual cited asset) is one API call away and the task is demo-critical — upgrading
  a defensible guess to a confirmed fact is worth the extra few minutes, and it changes
  what you'd tell a human if they asked "are you sure?".

## Connections to Existing Knowledge

- `jengowork-attachment-download-url-not-under-items-prefix-3053.md` — the endpoint
  shape this session reused to actually fetch the asset.
- Adjacent to the orchestration prompt's own PRE-MERGE-DESIGN-CONFIRMATION-GATE and
  INHERITED-HUMAN-GATE-LABEL checks, but distinct: those are about *taste* decisions
  needing a human sign-off; this is about resolving a *factual* self-contradiction in
  auto-transcribed task text, which a primary source can settle without needing a
  human round-trip at all.

## Actionable Takeaways

- Self-contradictory color/attribute wording in a meeting-filed task is not
  automatically a `needs input` blocker — check for a cited source asset first.
- On tasks.a client project.com (JengoWork), always use `GET /api/attachments/{id}` to
  download an attachment by id; every other guessed shape 200s with the SPA shell.
