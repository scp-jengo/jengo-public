---
title: Cross-repo companion-PR verification blocked by a sibling repo's stale manual deploy
source: task 869ejuycr (WhatsApp bridge Whisper transcription + media availability), jengo-agi PR #112 review round 3 fix
type: pattern
date_integrated: 2026-08-26
tags: [verification, deploy-lag, cross-repo, whatsapp-bridge, jengo-agi, companion-pr]
relevance_to_jengo: applies to every task that ships a fix in one repo (jengo-agi) depending on a companion PR already merged in a SEPARATE repo (whatsapp-bridge) that has no CI/CD and is deployed manually
---

# Cross-repo companion-PR verification blocked by a sibling repo's stale manual deploy

## Core Claims
1. When repo A's fix (e.g. jengo-agi's `WhatsAppService.DownloadMediaAsync`) depends on a
   contract already merged to repo B's `develop` (e.g. whatsapp-bridge's
   `DownloadMediaRequest(ChatJid, MessageId)`), reading B's *source* on `origin/develop` only
   proves the contract exists in git — not that the LIVE server B's endpoint calls actually
   implements it yet.
2. A repo with no CI/CD (manual VPS deploy, confirmed via its own `AGENT_PROGRESS.md`: "no
   CI/CD, manual-copy deploy") can sit merged-but-undeployed indefinitely. Live behavior then
   silently reflects an OLDER contract than the one just read from source.
3. This is invisible from repo A's side: repo A's own build is clean, its own logic is
   correct, and a live call to repo B's endpoint fails in a way that LOOKS like a bug in repo
   A's request shape (e.g. a 400 "MediaKey/MediaUrl field is required" — a schema that predates
   the very fields A is now sending).
4. `GET /api/version`'s `buildTimeUtc` field (or equivalent — any deploy-stamp endpoint) on
   the SIBLING repo is the fastest, cheapest way to detect this: compare it against the
   companion PR's merge timestamp. A `buildTimeUtc` weeks older than the merge is conclusive
   proof the sibling hasn't redeployed, with zero guessing.

## Key Concepts
- **Companion PR**: two PRs opened together across two repos for one ClickUp task, each
  depending on the other's contract (here: whatsapp-bridge PR#5 + jengo-agi PR#112).
- **Deploy lag**: the gap between "merged to develop" and "actually running in production" —
  invisible in git, visible only by querying the live server's own version/build stamp.
- **Manual-deploy repo**: a repo with no build-agent/CI auto-deploy (check `AGENT_PROGRESS.md`
  or `C:\buildagents\<repo>\` for its existence before assuming any auto-deploy exists).

## Architecture / Mechanism
Diagnostic sequence used this session:
1. Read the companion repo's actual merged source on `origin/develop` (not the PR body's
   claims) to confirm the request/response contract the dependent fix needs.
2. Live-`curl` the SAME endpoint with the NEW contract's shape. If it 400s/omits the new
   fields, the live server doesn't match `develop` yet.
3. `curl <companion>/api/version` (or read its build-stamp equivalent) and compare
   `buildTimeUtc`/commit SHA against `gh pr view <companion-PR> --json mergedAt`.
4. Check `C:\buildagents\<repo>\` for an existing build-agent — if absent, deploy is manual
   and this lag can persist indefinitely without any automatic signal.

## Implications for Jengo
- Never conclude a dependent fix is "not working" from a live 400/missing-field response
  alone when the fix depends on a companion PR in a DIFFERENT, no-CI/CD repo — check the
  sibling's live deploy stamp before assuming the dependent code is wrong.
- The correct write-up in this situation states plainly: request/response shapes were
  verified against the sibling's actual merged source (not guessed), the happy path is
  blocked purely by the sibling's deploy lag, and redeploying it is a human/ops step outside
  the current task's repo and outside any auto-deploy this task's own repo might have.
- Do NOT attempt to redeploy the sibling repo yourself to "unblock" verification — that is a
  manual VPS operation on a different repo/task's surface, outside the current PR's scope and
  outside the "never redeploy without explicit permission" rule.

## Connections to Existing Knowledge
- Sibling pattern for the SAME-repo case: `live-symptom-traces-to-stuck-deploy-pipeline-not-missing-code-869enmgj9.md`
  (there the stuck deploy blocks the SAME repo's own fix from going live; here it blocks a
  DEPENDENT repo's fix from being verifiable, even though that repo's own deploy is fine).
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — the isolated
  Kestrel-instance technique (fake ClickUp key, maxConcurrent 0, ClickUp worker disabled) used
  here to safely exercise the real `WhatsAppService` against the REAL production WhatsApp
  bridge (read-only calls only) without touching this host's live orchestrator.
- `whatsapp-bridge-whisper-transcription-869ejuycr-refined.md` — original task memory, flags
  the same companion-PR relationship.

## Actionable Takeaways
- When a task's "How to test" is a cross-repo round trip, always check BOTH repos' actual
  live deploy state (not just "PR merged") before writing verification evidence — a build-clean
  + logic-correct PR can still be honestly reported as "verified except for X, blocked on
  sibling repo's deploy" rather than a false "fully verified" or an unnecessary "feedback"
  status downgrade.
- `GET /api/version`/build-stamp comparison is a 10-second check that turns "why is this
  failing" into a concrete, evidence-backed diagnosis instead of a guess.
