# Deploy Pipeline Verification Protocol

**Status:** Design / experimental. Applies whenever a merged and reviewed fix is reported as "still not working live".

## The trap

"The PR is merged and reviewed" and "the live environment runs this code with fresh data" are different claims. When deploy and/or data sync are decoupled from the merge (scheduled jobs, FTP pushes, manual publish buttons), a merged fix can stay invisible indefinitely with zero errors anywhere. The silence is the symptom.

Two failure classes look identical to the user ("nothing changed") but have opposite fixes:
- **Deploy gap**: the runtime serving the request never received the new code.
- **Sync gap**: the runtime has the new code, but the specific record was never refreshed through it.

Writing a second code PR fixes neither.

## Mandatory steps before treating "still not working" as a code bug

1. **Re-verify the merged code.** Read the current files on the target branch directly. Do not trust an earlier "approved and merged" comment. If the code is wrong, fix it normally. If it is correct, continue.
2. **Find the deploy log of the target environment and read its last entry.** Compare that timestamp with the merge timestamp of the fix. A log that is silent since before the merge makes the pipeline, not the code, the prime suspect.
3. **Check the mechanism that actually runs the deploy**, not just the script:
   - Scheduled or cron-triggered: inspect the scheduler state and last run time/result. A last run that stalls at the log's last entry means the job stopped firing (different fix than a job that runs but fails silently). Job names can collide across machines: check the machine that really serves the affected environment.
   - Manual or on-demand (no CI, no scheduler): there is nothing to inspect. Diagnose from the artifact: fetch the served `index.html`, resolve the hashed bundle name, fetch it, and compare its `Last-Modified` with the merge timestamp. Do this for every plausible environment (test and prod); diffing the same feature string across environments also tells you which environment the reporter is really looking at. For auth-gated API routes, an anonymous request distinguishes 401 (route exists) from 404 (route not deployed).
   - Your own orchestrator or tooling binaries: the same logic applies recursively. A binary timestamp newer than the fix commit does not prove the fix is in it (a stale local clone can build a newer binary without recent commits). Verify with a direct string search of the artifact.
4. **Even when the job is enabled, ran recently and exited 0, check coverage.** A healthy log only proves the job ran, not that its file list was complete. Typical silent gaps: a shared exclude list applied to a call site where an excluded directory is a real artifact, and a build step that exists for one source tree but not for another. Trace backwards from "which file should be live" through every producing step.
5. **For features gated behind an explicit publish or sync action**, confirm the specific record was re-synced after the fix landed on the target environment.
6. **Report, do not self-fix.** Restarting a deploy job or triggering a resync is a live-infrastructure action. Diagnose precisely (log timestamp vs merge timestamp, job state, sync recency) and hand the finding and recommended action to the owner.

## Related

- `LIVE_DATA_VERIFICATION_PROTOCOL.md`: sibling pattern, data-path staleness instead of code-deploy staleness.
- A deploy script that copies additively (instead of mirroring) can leave stale runtime files that break a fresh publish even though the deploy "succeeds". Prefer mirror semantics for deploy targets.
- Never redeploy or rebuild without explicit permission from the owner.
