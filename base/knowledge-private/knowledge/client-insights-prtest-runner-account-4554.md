---
title: Self-hosted CI runner for PRs executes untrusted code - isolate by account, not by flag
source: Task 4554 (JengoWork), security-scan intake finding
type: discovery
date_integrated: 2026-09-29
tags: [security, ci-runner, least-privilege]
relevance_to_jengo: any work touching scheduled tasks or CI on a host that also holds deployment secrets should check the run-as account first.
---

# A self-hosted PR-test runner must not share an account with deployment secrets

## Core Claims

1. A self-hosted PR-test runner (a scheduled task that checks out and builds/tests the head commit of every open PR) executes code before human review.
2. If that runner shares an account with deployment secrets, secret files and remote-access credentials, any PR can reach them. Check the real run-as account of the scheduled task, not the scan's static description.
3. There is no code-flag mitigation for "run untrusted PR code safely": `npm install --ignore-scripts` blocks postinstall hooks but not the PR's own test files, and `dotnet build`/`restore` executes NuGet build targets/source generators regardless of any CLI flag. The only real fix is environment isolation (least-privilege account, VM, or container), not a build-tool setting.

## Key Concepts

- **Self-hosted CI + untrusted PR code + shared secrets = classic supply-chain / lateral-movement vector.** Any repo running its own PR-test runner on a machine that also holds deployment credentials has this exposure by default unless explicitly isolated.
- **Testing = executing.** This is the structural reason flag-based mitigations don't work: the fix has to be about WHERE it executes, not HOW.

## Implications for Jengo

- Before refining or touching ANY self-hosted CI/build-agent scheduled task, check its run-as principal first; such runners often share a privileged account by default.
- Preferred fix: a dedicated non-admin local account for the runner, ACL-denied from every secret file, rather than full VM/container isolation (higher effort, no clearly required trade-off).

## Actionable Takeaways

- Any future security-scan finding about a self-hosted runner/scheduled task should have its actual run-as account verified live during refinement, not assumed from static analysis; the actual privilege level is what makes it "high" rather than "medium" severity.
