# task-imagery

Finds or generates the images a JengoWork task is waiting for, attaches them, posts one comment and moves the
task on - with a human check before anything goes live. Task 5030. Agent procedure: `skills/missing-imagery.md`.

```
python task_imagery.py brief   --task N                 what is needed / attached / missing / answered
python task_imagery.py find    --task N [--list L]      search every source for each missing asset (read-only)
python task_imagery.py run     --task N [--list L]      DRY RUN: the plan, no writes, no spend
python task_imagery.py run     --task N --list L --apply   attach + (generate) + comment + move status
python task_imagery.py generate --task N --role thumbnail  one realistic candidate (costs money)
python task_imagery.py attach  --task N --file F [--name X]   upload + read back
python task_imagery.py promote --task N --name AI-candidate-x.png   after approval: re-attach under final name
python task_imagery.py scan    --list L                 tasks that are blocked on missing imagery
```

All commands print one JSON document on stdout; progress goes to stderr. Needs Python 3 + `requests`.

## How it decides

1. `brief` reads the description and the HUMAN comments (Jengo's own comments are ignored) and extracts assets:
   `target: x.png` declarations, ChatGPT file ids / generation ids, and acceptance-criteria sentences that name a
   deliverable ("Desktop hero image generated ... and approved"). Bug/tuning tickets that merely mention an image
   produce nothing. An attachment satisfies an asset by exact target filename or by role name; `*REFERENCE*`,
   `*needs-revision*`, `*draft*` and `*candidate*` names never count.
2. For each missing asset, in order: inbox folder (exact filename / ChatGPT file id = **human-provided**) ->
   knowledge-base images -> WordPress media library (public REST) -> same filename on a sibling task -> generation.
   Everything except an inbox exact match is a **candidate**.
3. An asset with an upstream approved copy (ChatGPT ids in the task) is never replaced by a generated one.
4. Generation: `gpt-image-1` (falls back to `dall-e-3`), realism-guarded prompt, then a vision realism check
   (`gpt-4o-mini`); a failed check regenerates with the issues as feedback (2 attempts) and is never attached.
5. Outcome -> status: `ready` -> todo; `needs-approval` / `blocked-missing` -> `needs input`. One comment, ASCII
   only (JengoWork corrupts typographic characters). A second run is a no-op (`already-ran`) and surfaces the
   human's reply.
6. The move into `needs input` passes the TaskManager human-input gate (task 5426, 422 `input_summary`): the comment
   therefore leads with `**What I need from you:** <one sentence>` and keeps the `[IMAGERY]` report inside a
   `<details>` block (`has_marker` finds it on any line start). `run` reports `status_move` (`moved`, `err`, `gate`)
   and `waiting_on_human`; only when that is true is the task really parked.
7. A generic signal (no asset list, only a keyword in the title/description - `image:title`) writes NOTHING without
   `--allow-generic`: outcome `generic-needs-confirmation`, no comment, no move, no upload, no search.

Nothing is ever uploaded to WordPress or published. Spend cap: 3 generation attempts per run (a retry after a
failed realism check counts), 12 per day (`TASK_IMAGERY_LEDGER`). The inbox default is `C:\jengo-assets\inbox`.

## Tests

```
python -m unittest -v        # unit tests + a real-HTTP round trip against a local fake JengoWork server
```

No network, no spend. The fixtures are the real wording of tasks 4477 / 4495 / 4314 (and 4587 for the
"code feature that mentions an image" case). `input_gate.py` emulates the server's human-input gate for both the
fake API and the fake HTTP server, so a comment shape the real server would refuse fails the tests.
