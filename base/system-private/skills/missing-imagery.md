# Skill: missing-imagery

A task is waiting for pictures that are not attached yet. This skill finds them, or generates realistic
candidates when none exist, attaches them to the task, posts one comment and moves the task on - with a human
check before anything goes live. It replaces the manual routine the owner used: a dedicated ChatGPT chat per task
("the images are missing, find them in this chat, if not generate them, add them to the task, move the task").

Origin: JengoWork task 5030 (meeting 2026-10-07 HNTKC8). Tool: `tools/task-imagery/task_imagery.py`
(README next to it). Dispatch hook: the TODO prompt in jengo-agi (`BuildMissingImagerySection`).

## When to use

- A TODO/refinement session on a task whose text asks for images (hero, thumbnail, photos, "Village Experience
  imagery") and the task has no matching attachment yet.
- NOT for tickets that only mention an image (bug fixes, compression, alt text, layout) - the tool ignores them
  and so should you. Read the brief before acting.

## Procedure

```bash
T="python <jengo-root>/jengo-system-private/tools/task-imagery/task_imagery.py"
$T brief --task <id>                   # what is needed / attached / missing + what a human already answered
$T run   --task <id> --list <listId>   # DRY RUN: plan only, no writes, no spend
$T run   --task <id> --list <listId> --apply   # does it: attach, (generate), comment, move status
```

1. **Read the brief.** `requirements[]` are the assets the task needs; `state` is `missing`, `reference_only`
   (a "REFERENCE / needs-revision" file does not count) or `satisfied`. `missing_count == 0` -> this skill does not
   apply, carry on with the normal implementation. Check each requirement is a real deliverable of THIS task.
2. **`workflow_state.posted` is true** -> the routine already ran. Never regenerate. Read `human_replies`:
   approved -> `promote --task <id> --name <candidate file>` (re-attaches it under its final name) and continue
   implementing; changes requested -> `run --force` after adjusting; no reply -> stop, post nothing.
3. **Dry-run, then `--apply`.** The routine searches in this order: task attachments -> the image inbox
   (`C:\jengo-assets\inbox`, files the owner or the team drop there - exact target filename or ChatGPT file id)
   -> knowledge-base image folders -> the project's WordPress media library (public REST search only) -> same
   filename on sibling tasks -> **generate** (last resort, `gpt-image-1`, max 3 generation attempts per run - a retry
   after a failed realism check counts - and 12 per day).
4. **Outcomes** (the tool posts ONE comment and moves the status itself):

   | outcome | meaning | task goes to | you do |
   |---|---|---|---|
   | `ready` | every asset was human-provided (inbox exact match) | stays/moves to `todo` | continue implementing |
   | `needs-approval` | candidates attached (reuse or generated) | `needs input` | if `waiting_on_human` is true: stop; emit `HUMAN_ONLY: awaiting image approval` |
   | `blocked-missing` | approved asset exists upstream (ChatGPT) and cannot be fetched, or nothing found | `needs input` | if `waiting_on_human` is true: stop; emit `HUMAN_ONLY: image transfer needed` |
   | `generic-needs-confirmation` | the only signal is a keyword in the title/description, no asset list; **nothing was written** | unchanged | treat as a normal implementation task, unless its goal is sourcing/producing pictures - then rerun with `--allow-generic` |
   | `nothing-missing` / `already-ran` | no-op | unchanged | follow step 1/2 |

   **The task only counts as parked when `waiting_on_human` is true.** The move into `needs input` goes through the
   TaskManager human-input gate (task 5426): the server refuses it (422, gate `input_summary`) unless the newest
   comment's first line is `**What I need from you:** <one sentence, max 120 chars>`. The tool writes its comment
   that way (the ask first, the `[IMAGERY]` report collapsed below it), so the move normally lands. Always read
   `status_move`: `moved: false` or an `err` / `gate` key means the task did NOT move (a 200 can still carry `err`
   for a human-only lane). Then do NOT emit `HUMAN_ONLY:` (it starts a 30-day cooldown on a task that is not even in
   a human lane); report what the gate said, make one repair attempt (a comment that leads with the ask, then one
   status PUT) and never retry-loop.
5. **Look at every generated image yourself** (Read the PNG from `C:\temp\task-imagery\task<id>\`). The built-in
   vision check is only the first filter; you are the second. If something is implausible, regenerate
   (`run --force`) or leave it out of the comment - do not ship a doubtful candidate.

## Hard rules

- **Real photos first, generation last.** the owner (2026-10-07): "way too much AI generated ... find something
  better", "you need a real picture ... a bit realistic". A three-winged bird and a chef cooking on a lake were
  the examples. The prompt enforces documentary-style, physically plausible scenes and the vision check rejects
  impossible details; both are a filter, not a guarantee.
- **Never replace an approved asset.** If the task carries a ChatGPT file id / generation id, an approved image
  exists upstream; it is not substituted by a generated one (`unresolved-upstream`). Ask for the transfer
  (ChatGPT side `upload_attachment`, or drop the file in the inbox). `--allow-replace-upstream` needs a human decision.
- **Human check before anything goes live.** The tool only attaches to the task. It never uploads to WordPress,
  never edits a site, never marks a generated image as approved. Generated/reused images are candidates
  (`AI-candidate-*`, `candidate-*`) until a human replies.
- **Generic signal = no writes.** A task with no asset list (`requirements` is just `image:title`, "photos needed")
  is only a keyword hit: an ordinary feature ticket such as "Add an orb face image picker to the admin" produces the
  same signal. Without `--allow-generic` the tool answers `generic-needs-confirmation` and posts, attaches, searches
  and moves NOTHING, also with `--apply`. Only pass `--allow-generic` after reading the brief and concluding the
  task's goal really is sourcing or producing pictures.
- Cost is capped (3 generation attempts per run, 12 per day ledger). Do not loop around the cap.

## Setup / knobs

`JENGO_IMAGE_INBOX` (default `C:\jengo-assets\inbox`, a folder on the orchestration host; created 2026-10-17 and
named in the comment the tool posts when it needs files, so nobody is expected to know it by heart), `JENGO_IMAGE_LIBRARY` (`;`-separated, default the
knowledge-base `proposals` folder), `TASK_IMAGERY_OUT`, `TASK_IMAGERY_LEDGER`, `OPENAI_API_KEY` (else vault
`openai` = vault entry), `JENGOWORK_API_KEY` (else vault `taskmanager`).

## Known limit

Images that exist only inside a ChatGPT conversation (tasks 4477, 4495: only `file_...` ids) cannot be pulled
from this host: ChatGPT file ids are not reachable with an API key. The transfer must be pushed from the ChatGPT
side (JengoWork MCP `upload_attachment`) or dropped in the inbox. This skill reports exactly which assets are
waiting; it does not guess.
