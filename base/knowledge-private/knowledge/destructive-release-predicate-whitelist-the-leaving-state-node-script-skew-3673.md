---
title: Destructive "customer left" predicates must whitelist the leaving state; node-image scripts do not reach existing nodes
date: 2026-09-21
source: review of task 3673 (jengo-cloud-plane #17 + jengo-cloud-workspace #84)
level: 2
---

# Whitelist the leaving state, not the staying states

`PoolLifecycleService.ReleaseReasonAsync` (jengo-cloud-plane) decides whether a customer's pool
account is deleted. First version: `if (subs.Any(s => s.Status is "active" or "suspended")) return null;`
then "release if any subscription is cancelled". That is fail-OPEN for every status the author did not
list. The code base already had a third one, `pending-activation` (paid plan awaiting billing
activation, Program.cs onboarding), and a header comment documenting only `active|cancelled|suspended`.
A cancelled + pending-activation plan switch would have released a live account after 60 minutes.

Rule: for any step that deletes customer data, the predicate is `ALL evidence says gone`
(`subs.Count > 0 && subs.All(s => s.Status == "cancelled")`), never `NONE of the states I know mean
staying`. Model comments that list an enum are a claim to grep against, not a fact: grep
`Status = "` across the repo for the real value set before trusting the list.

Verification trick: to prove a regression test really guards the change, restore the ORIGINAL
predicate from `git show HEAD:<file>` (not a hand-written approximation - my first "mutation" changed
the semantics of the aggregate and falsely passed) and confirm the test fails.

# Scripts baked into a node image only reach NEW nodes

`image/pool-deluser.sh` is installed by `setup-pool-node.sh` at node creation. Adding a flag
(`--archives-only`) to it and calling that flag from the portal means every node created before the
PR rejects the call (exit 2, before anything destructive). Here it fails closed (archive purge never
completes, node never scales down), but nothing in the PR or docs said so. When a change spans
"image script + orchestrator that calls it", the review checklist is: what do already-running nodes
have, and does the failure mode stay safe? Also check `|| true` on the step that produces the only
copy of the data (tar before rm -rf): a swallowed archive failure silently voids a retention promise.

Related: [[fail-open-empty-list-used-as-ground-truth-in-diff-gate-750]] (same fail-open family),
jengowork status PUT to `testing` also needs a comment posted first (422 gate=comment), see
[[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]].
