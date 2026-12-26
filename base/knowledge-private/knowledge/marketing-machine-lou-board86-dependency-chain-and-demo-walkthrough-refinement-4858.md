---
name: marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858
description: Marketing Machine (Lou) = JengoWork list 86, built inside the jengo-knowledge repo; task dependency chain 4852-4859 and how a "walk through it live with a domain expert" ticket was refined (task 4858)
metadata:
  type: project
---

# Marketing Machine (Lou), board 86: chain + the demo walk-through ticket (4858)

## Core Claims

1. **Board 86 is JengoWork list 86** ("Marketing Machine (Lou)", repo `<github-org>/jengo-knowledge`,
   the same codebase as JengoKnowledge/board 75, live at knowledge.a client project.com; target
   JK project `marketing-machine-lou`, id 95 per task 4852). Tasks on 2026-10-04: 4852 architecture,
   4853 intake, 4854 folder-per-block storage, 4855 block UI, 4856 examples generator, 4857 tiering,
   4858 demo walk-through, 4859 explanation content, plus auto-created 4863/4864 (deploy version,
   branch reconcile). All were `backlog` when 4858 was refined.
2. **Dependency chain (traced, not stated in one place):** 4852 (block definitions) -> 4854
   (folders). 4853 + 4855 + 4856 -> 4858 (walk-through) -> 4859 (explanation texts/videos start only
   after it). 4857 (tiers) is independent. Task 4858's own text only names 4853 + 4855, but
   "generate all blocks" consumes 4856, so 4856 was added as a HARD PREDECESSOR.
3. **Website import already exists** (`WebsiteCrawler.cs`): WordPress sites via wp-json, other sites
   via a BFS HTML crawl capped at 500 pages; a re-import creates a new version. A JS-only site will
   import thin, so pick a server-rendered brand for a demo.
4. **Block count mismatch:** 4852 says 13 blocks but lists 14 labels (Purpose ... Presence). The
   source screenshot (`e:\downloads_archive\marketing system.jpg`) is not on this host. The final
   block definitions from 4852 decide.
5. **Unverified flag for 4854:** HANDOFF.md says the JK git interface is read-only (push 403), yet
   the repo has `GitPushIngestService.cs` and a closed push PR (#11). Whoever refines/builds 4854
   ("git-versioned folders") should check which is current.

6. **Resolved in task 4854 refinement (2026-10-04):** push to the JK git mirror DOES exist on develop (`GitPushIngestService`, files/ only, DB is source of truth; HANDOFF.md is outdated). But the mirror flattens folders into `files/<name>` and the push ingest rejects subdirectories, so a folder-per-block layout is NOT visible in git today. 4854 therefore carries a Done-when item for a mirror change (one folder level) with a flat-prefix alternative.

## Why this matters

- A "do it live with person X" ticket is not an agent task end to end. Split it: the session itself
  is `manual only`; the agent-doable parts are the dry run on a test brand, fixing/filing blockers
  before the human sits down, and turning the session notes into board tasks. Putting that split in
  Done-when keeps a later TODO dispatch from either pretending to hold the session or bouncing.
- When a ticket says "as soon as A and B work", trace what each Done-when step actually consumes
  before trusting the named gate; here the missing predecessor was the generator.
- Mechanical: the first spec draft was 2509 chars against the 2485 hard cap. Check length in the
  payload-building script (assert) before the PUT, not after.

## Update 2026-10-04 (task 4852 done, PR #42)

Claims 4 and 5 are answered: the block count is settled at 14 (4+3+2+3+2; "13" was a miscount) and git push on `files/` exists (docs/git-interface.md is
current, HANDOFF.md is stale). The chain gained a node: task 4916 (block definition store) is now a hard predecessor of 4854, 4853, 4855, 4856, 4858,
4859. Details: [[marketing-machine-lou-4852-block-layer-design-14-blocks-definition-store-4916-jk-code-gaps]].

## Connections

- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]] (board N = list N; JK platform state)
- [[refinement-multi-level-foundational-dependency-vs-single-sibling-capability]] (predecessor chain = `refined` with HARD PREDECESSORS, not `needs input`)
