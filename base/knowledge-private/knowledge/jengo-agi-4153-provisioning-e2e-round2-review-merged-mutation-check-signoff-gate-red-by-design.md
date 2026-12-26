# 4153 agent-provisioning E2E, review round 2: approved and merged (PR #291)

- Round 1 (CHANGES REQUESTED, rc 20) found in-memory component tests only. Round 2 replaced them with a harness over the real NodeRegistryService, reconciler and actual-state HTTP endpoint, a CI workflow and a Done-when coverage map for #4142-#4152.
- Review method that worked: merge develop into a detached worktree (only AGENT_PROGRESS.md conflicted, both entries kept), clean rebuild, run the suite twice, run the whole project (2593 passed), then ONE mutation check: disable the foreign-manifest guard in ReportNodeActualState, confirm exactly OneNodeCannotRewriteAnotherNodesActualState_OverHttp fails, restore with git checkout.
- The epic sign-off gate (Category=AgentProvisioningSignOff) is red on purpose while #4151/#4152 are unmerged; do not read that as a failed PR.
- Open: first GitHub Actions run unobserved (agent PAT cannot read checks/statuses, 403); acceptance job should become a required check on develop (human); node/Vault/Lango/git remote are doubles.
- Side effect to know: manifests with an inline secret in Env can no longer be updated until they use a vault: reference.
- Merging jengo-agi PRs is the normal path: self-deploy is automated, throttled and drained (see jengo-agi-redeploy-ticket-premise-stale-self-deploy-already-shipped-5542-verify-only-5690).
