---
title: JengoWork attachment endpoint as a file-delivery channel when the target location is unreachable
type: discovery
date_integrated: 2026-08-31
tags: [jengowork-api, attachments, restricted-board, e-drive]
relevance_to_jengo: gives every future task a working file-delivery channel when a task's target location is unreachable, and reframes "drive blocked" tasks on a restricted board into a two-part check (is the SOURCE unreachable, or just the DESTINATION?)
---

# JengoWork attachment endpoint + blocked-destination pattern

## Implications for Jengo
- Any future JengoWork task (any board) that needs to deliver a file to a human when the natural
  destination is unreachable should use `POST /api/items/{itemId}/attachments` (field `file`)
  rather than guessing at the ClickUp-v2 `/attachment` path (which 405s) or leaving output only on
  the dev server's local disk where the human would have to separately request file access.
- Future tasks on a restricted board should check whether their deliverable is read-existing-content
  (bare needs-input) or create-new-content (do the agent-doable part, stage + attach, needs-input
  only for the final relocation step) before defaulting to the same short diagnosis-only response
  for both shapes.

## Actionable Takeaways
- Use `POST /api/items/{itemId}/attachments` (not `/api/v2/task/{id}/attachment`) whenever a
  JengoWork task needs a real file delivered to the human.
- On a restricted board, distinguish "needs existing content" (needs-input on sight) from "produces
  new content" (do the doable part, stage + attach, needs-input only for the relocate step) before
  routing.
- For any public-source capture, identify the real subject via an independent public registry before
  visiting any URL, never transcribe exact wording from a screenshot read, and always note which
  sources are structurally login-blocked rather than silently omitting them.
