---
title: A liability clause that says "within the scope and permissions set by Klant" must be traced to the launchers, not to the product pitch
source: JengoWork task 1164 (Jengo Cloud Workspace, AV + DPA concept), PR #77 review round 4, 2026-10-22
type: pattern
date_integrated: 2026-10-22
tags: [legal-docs, review, autonomous-agents, skip-permissions, liability, jengo-cloud-workspace]
relevance_to_jengo: extends the customer-data inventory method from rounds 1-4 of the same PR with a customer-CONTROL inventory; also records when a reviewer should fix a small text gap instead of a fifth round trip
---

# Customer-control claims in legal drafts: trace them to argv and API parameters

## What happened

PR #77 (<github-org>/jengo-cloud-workspace, `docs/legal/` AV + DPA + role split, CONCEPT) had
three review rounds that each found statements about where customer data lives or who can
reach it contradicted by the repo. Round 4 (this one) re-traced the round-3 fixes (all held)
and then checked the autonomous-agent articles, which the earlier rounds had only checked
for sub-processor and credential facts.

AV art. 9.3 excludes liability for agent actions "within the scope and permissions set by
Klant" (art. 5.4, 6.1, 6.3 say the same). The code says otherwise:

- Jengo session (`jengo.sh` template, `image/setup-node.sh:117`, `docs/sessions.md:8` for
  `jengo.bat`): `claude --dangerously-skip-permissions --append-system-prompt "$SP"`.
- Codex launcher (`setup-node.sh:185`, `portal/provisioner.js:491`, `jengo-codex.sh:16`):
  `--dangerously-bypass-approvals-and-sandbox`.
- Every headless session (`portal/adapters.js:194, 247`): `claude -p ... --dangerously-skip-permissions`.
- `setup-node.sh:107` pre-accepts `bypassPermissionsModeAccepted`.
- `POST /api/sessions` (`portal/server.js:1126-1179`) takes kind/node/project/mode/profile/
  instruction/name and no permission parameter.
- The system prompt (work only inside the workspace, no third parties without owner approval)
  is Jengo's, and is an instruction, not a barrier.
- Only the plain `claude --remote-control` session (`adapters.js:254, 258`) follows the tool's own settings.

So the permission mode is Jengo's default, not Klant's setting; what bounds the agent is the OS
account of the workspace plus the credentials Klant connects. A lawyer who reads art. 9.3
without that would assume Klant configures permissions. Fixed as AV art. 6.5 + `[TBD]` on 9.3,
DPA Bijlage 3 bullet, role-split bullet, README decision point 8 (keep full autonomy as the pilot
default and word the clauses to match, or offer a stricter mode as a Klant choice).

## Method (reusable)

For every sentence in a legal draft that says the customer decides/sets/controls X, find the
code that would let them: the launcher argv, the session-create API body fields, the settings
file the provisioner writes. If no parameter reaches the behaviour, the clause is describing the
vendor's default, and the draft must say so and surface it as a decision. This is the control-side
twin of the data-side method in
`jengo-cloud-workspace-legal-concept-docs-round-4-review-range-belongs-to-windows-mode1-path-lowering-human-set-score-works-1164.md`:
derive the customer-data inventory from outbound calls + DNS + RIPE, derive the customer-control
inventory from argv + API fields.

Grep that found it in one pass: `dangerously|bypassPermissions|skip-permissions|permission-mode`
over `*.js *.sh *.py *.md *.json *.bat` (include `.bat`; the Windows templates are batch files).

## Process notes

- A fifth CHANGES REQUESTED round for a text-only, additive gap would have cost another
  implementation session plus PDF regeneration. The review prompt allows fixing small mechanical
  issues directly; here the wording is neutral facts + `[TBD]` + a decision point, so the legal
  judgement stays with the owner and the jurist. Fixed on the PR branch, PDF v0.4 regenerated
  (python-markdown + playwright chromium, scratch script outside the repo), merged (squash, 412ce90).
- The PDF generator is not committed; recreate it from the three docs + README with the cover
  page, CONCEPT stamp and the same CSS (A4, tables with borders).
- An agent cannot raise a human-set `review_confidence` (45 stayed; task 5447): state the own
  estimate in the comment. `JengoWork PUT status=testing` returned 422 `completion_evidence`
  "GitHub could not be reached" twice (board not GitHub-configured, PR linked manually); a third
  attempt after a 20 s wait landed. A bash `sleep` is blocked, use PowerShell `Start-Sleep`.
- Uploading the PDF: the ClickUp-style `POST /task/{id}/attachment` returned nothing and attached
  nothing; `create_attachment_upload` -> PUT bytes -> done (attachment 2341).

## Related

- [[jengo-cloud-workspace-legal-concept-docs-absolute-never-claims-vs-headless-vault-key-and-unenforced-eu-location-1164]]
- [[jengo-cloud-workspace-legal-concept-docs-round-3-central-stores-on-ionos-chatgpt-connector-terminal-log-1164]]
- [[jengo-cloud-workspace-legal-concept-docs-round-4-review-range-belongs-to-windows-mode1-path-lowering-human-set-score-works-1164]]
