---
title: TaskManager 5992 - the "columns in the needs human attention screen" picture is a dark text screenshot of the NHA v2 spec; pink input column already live
source: JengoWork task 5992 (board 3), live meeting A8NAKO 2026-10-20 07:39-07:41 UTC, attachment 2264, HumanAttentionView.tsx on develop 73fd6199
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, nha, needs-human-attention, triage, duplicate, image-reading, prioritize]
relevance_to_jengo: a picture-only ticket (empty description) hides its whole spec in an attachment; reading it correctly turned a "new design" into a duplicate of work already tracked
---

# Task 5992: picture-only ticket = the NHA v2 spec again

Dispatched with the TODO template while live status was `prioritize backlog` (score-first triage, no worktree, no PR, no code). Stored V5 / E8 / U5 / IC65, moved to `prioritize input`, the owner (user 1) assigned.

## What the ticket was

Title "columns in the needs human attention screen", description empty, one the owner comment ("attached a picture with the description of which columns we need..."). Everything is in attachment 2264 (`GET /api/attachments/2264`, 475x229 PNG). the owner created it at 07:40:40, pasted the picture at 07:40:45 and said in the meeting "Text picture with... the description of which columns we need" (transcript 07:41:16). So 5992 is the carrier of the written column description that sibling tasks 5991 and 5993 quote from the transcript.

## Reading the picture

The PNG has a transparent background with dark text, so a viewer that renders it on a dark surface shows near-invisible text (the owner himself said "it's even partly transparent"). Recipe that made it legible: flatten the RGBA onto a black background, convert to grey, min-max normalise, `ImageOps.equalize`, resize 3x with LANCZOS, then Read the result (`python -I`, PIL + numpy are installed). Content, cut off mid-sentence after "for instance":

1. First lane Draft: add new items there, Ready button -> draft ready -> prioritize backlog -> the whole workflow.
2. Next lane, collapsed: Future work, two lanes someday + soon; Ready button -> schedule ready -> refinement backlog.
3. Pink needs-human-input column: all human-input items; text input when a written explanation is requested, choice buttons when the user must choose.

## Where each part stands (develop 73fd6199)

- Pink input column: live. `HumanAttentionView.tsx` has the pink dot (`#ec4899`) column, an inline textarea reply (task 5601) and A/B/C choice buttons (task 5543).
- Draft lane and future-work lane: not built; they are the first two checkboxes of the NHA v2 task (5953), and the draft lane is also the separate slice task 5993 (already scheduled by a sibling session). The server view only has Input/Approval/Acceptance (`HumanViewController.Column` enum).
- So 5992 adds no scope. Same family as [[taskmanager-5991-nha-six-column-lanes-triplet-overlaps-5953-prioritize-input-merge-question]] and [[taskmanager-5953-nha-v2-triaged-v21-e21-u8-ic75-human-view-three-columns-five-forks]].

## Decision

Agents cannot mark a task obsolete, and `prioritize ready` would hop it into schedule backlog as a duplicate of 5953/5993. So: score honestly for what is left (future-work lane only: V5 / E8 / U5), IC65 (visible text clear, tail of the picture missing, keep-apart question open), `prioritize input`, one-line ask "mark this task obsolete", option B = keep as the future-work slice at 5/8/5. A short pointer comment on 5991 says the picture it could not find is here and does not differ from the spec.

## Reuse

- A ticket with an empty description plus a pasted image: pull the attachment list (`/api/items/{id}/attachments`), download from `/api/attachments/{id}`, and read the image BEFORE scoring; transcribe the text into the comment because the next reader sees the same unreadable picture.
- Match the transcript timestamp to the item's activity log (`/api/items/{id}/activity`) to tie a spoken "this picture" to the task that holds it (same technique as the 5995 note).
- Comment body via the Write tool, ASCII only, post comment first, then ONE PUT with scores + status (comment gate), then `assignees.add [1]` because moving into an input lane unassigns Jengo.
