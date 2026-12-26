---
name: jengowork-comment-delete-endpoint-405-not-supported
description: "JengoWork's DELETE /api/v2/comment/{id} (and /task/{taskId}/comment/{id}) returns HTTP 405 — comment deletion is not implemented, unlike what the orchestration prompt claims"
metadata:
  type: project
---

The orchestration prompt (AgentCoordinator.cs, PRE-POST RACE RE-CHECK section) tells an agent
that found a wrong-content comment on a task to fix it via
`DELETE <internal-url>`. On tasks.a client project.com
(JengoWork, ClickUp-v2-shaped API) this returns HTTP 405 Method Not Allowed — tried both
`/api/v2/comment/{id}` and `/api/v2/task/{taskId}/comment/{id}`, both 405. Comment deletion is
simply not implemented server-side; this isn't a permissions or routing issue, it's a missing
endpoint.

**Confirmed:** 2026-08-31, task 1113 (SEO God, board 5) — accidentally posted a comment
claiming a PR was "merged into develop" when it was actually only open/ready-for-review (a
copy-paste artifact from drafting two near-identical comment bodies). Attempted the documented
DELETE fix; both endpoint shapes 405'd.

**Fix used instead:** post one short follow-up comment plainly naming the wrong comment (by its
returned `id`) and stating the correction, then move on — don't retry DELETE, don't loop trying
alternate endpoint shapes beyond the two documented ones above.

**Fixed in the prompt itself:** AgentCoordinator.cs's PRE-POST RACE RE-CHECK section now says to
try DELETE first but expect 405 on JengoWork specifically, and to post a correction comment
instead of retrying.

See [[clickup-curl-vs-powershell-cross-task-contamination]] for the related class of bug (wrong
comment body from a stale/racy temp file) this DELETE instruction was originally written to
clean up after.
