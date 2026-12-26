# Audit ticket that names an old tool: look for the path that superseded it, and check what is live (task 6046, JCW)

## Core Claims

- A "verify that tool X still works with component Y" ticket can be overtaken by a newer path built in a sibling task. Task 6046 (Jengo Cloud Workspace) asked to verify `installer/install_remote.py` (SFTP adopt, mode 1) against the current node image for a customer's own Linux VPS. The real answer was twice different from the premise: the tool never ran the node setup at all, and a pull-based "bring your own VPS" bootstrap (task 4973, PR #97, `portal/byo/byo-bootstrap.sh`, `docs/byo-vps.md`) had already replaced it for that use case.
- The local checkout was 14 commits behind `origin/develop`, and every one of the BYO files was in those 14 commits. Reading the working tree would have produced a confident, wrong audit ("install_remote.py is the only adopt path"). The freshness pre-check from the refinement skill is what surfaced it.
- "Merged" is not "live" here either: the live portal (`C:\jengo-portal`) had no `byo/` folder, `provisioner-config.json` had no node-image artifact or heartbeat URL, and the public `bootstrap.sh` URL answered 302. A ticket about onboarding a person onto that path needs those three facts, not just the merged PR.

## Mechanism

- `install_remote.py` pushes `image/`, `templates/`, `scheduler/`, `portal/` and runs `image/setup.sh` on Linux. `setup.sh` is only the base workspace (user, Claude Code, ttyd, scheduler units). The node pieces (OIDC gate `node-gate.js`, allowed e-mails, Caddy TLS, heartbeat, `/healthz`) live in `image/setup-node.sh`, which also `source`s `/etc/jengo-node/node.env`. install_remote.py writes no node.env and never calls setup-node.sh.
- TLS facts the ticket had wrong: nodes use a wildcard-cert artifact (task 3586); acme.sh DNS-01 was only an ad-hoc incident fix; BYO nodes get their own per-host Let's Encrypt cert and never receive the wildcard key.
- BYO register (`portal/provisioner.js`) automates the Cloudflare A-record (vault, public IPv4 only, rolled back on failure) and the IAM redirect URI, so the ticket's "is it manual?" question had a clean answer.

## Implications for Jengo

- For any "does tool X still work" backlog ticket: before auditing X, list done/testing siblings on the same board and grep `origin/<branch>` log for the capability (`byo`, `adopt`, `bootstrap`). The audit's headline can be "use the other path".
- Reframe, do not silently rescope: keep the ticket's own question answered (the four checks), state the superseding path, and tell the dependent ticket (here the "a third party VPS adopten" task, which planned SSH credentials in the vault, contradicting the no-SSH-key design) in the same pass.
- Pre-seeded scores (value 21 / effort 21 / urgency 13 / intent 92) were kept or changed on judgment: effort dropped to 5 because the refined scope is audit + docs + follow-up tasks, and intent confidence dropped to 65 because the reframing is an inference.

## Connections to Existing Knowledge

- `refinement-local-checkout-stale-vs-origin-for-merged-pr.md` (the freshness pre-check that caught this)
- `jengo-cloud-workspace-4798-connected-but-failing-claude-installed-false-all-backends.md` (JCW node/portal context)
- Skill: `clickup-refinement.md` recent-shipped-duplicate check and sibling scope-overlap check (this is their "superseded tool" variant)

## Actionable Takeaways

1. Run the freshness pre-check first; read `origin/<branch>`, not the working tree.
2. For audit tickets, search for a superseding path (done sibling tasks plus `git log origin/<branch>`).
3. Check live deploy state with read-only probes (portal folder, config keys present/missing without printing values, public URL status) before listing blockers for a person-facing onboarding.
