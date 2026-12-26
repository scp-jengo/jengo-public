---
title: A "write the setup guide" ticket can cite tools that do not exist - build the guide from the real runbooks, then publish it three ways (task 6094, Jengo Cloud Workspace)
source: JengoWork task 6094 (board 3), execute dispatch on 2026-10-21, session run-cc4e6b16c231
type: pattern
date_integrated: 2026-10-21
tags: [jengo-cloud-workspace, setup-guide, jengoknowledge, pdf, playwright, python-markdown, ready-lane-cascade, ticket-premise]
relevance_to_jengo: Documentation tickets written from memory name installers, ports, folders and scripts that were never built; a guide copied from them would be wrong on every page. Also the repeatable recipe for the three-place publish (PDF on a task, repo, JengoKnowledge).
---

# Setup-guide ticket 6094: premise check, real sources, three-place publish

## Core claims

1. The ticket's "Implementation" named five things that do not exist: the repo `<github-org>/jengo-installer` (GitHub 404; the token sees only `jengo-cloud-plane` and `jengo-cloud-workspace` under <ci-account>), `install.py --user-id X --name Y`, an open port 8443, a `projects/jengo-cloud-workspace/CLOUDVALS.md` notes folder (absent on origin/main), and `huisstijl-documenten/huidig/pdf_service.py` (plus `E:` drive paths; this host is `C:`). The real install flows are in `<github-org>/jengo-cloud-workspace` `docs/`: `byo-vps.md` (Ubuntu 24.04, pull-based one-command bootstrap, ports 80/443 only), `installer-mode1.md` (Windows Server, operator runs `install-mode1.ps1`), `node-dns-iam.md`, `onboarding-credential-flow.md`.
2. The deliverable was still fully shippable: keep the ticket's section list (prerequisites, installation, first login, troubleshooting) and fill it from the runbooks. List every deviation in the closing comment so the accepter sees which ticket claims were wrong.
3. State the live reality inside the guide: the BYO route was merged but NOT deployed (no `byo` folder under `C:\jengo-portal`, no node-image or heartbeat keys in `provisioner-config.json`), so registering a server answers 503. A guide that implies a working path is worse than none.
4. "First login at tasks.a client project.com" conflates two systems: that is JengoWork (the task board); the workspace has its own address `https://<name>.workspace.example.com/` behind IAM.
5. The card read `acceptance` before any work: the ready-lane cascade (same mechanism as `board3-ready-lane-cascade-moves-unimplemented-task-to-acceptance-no-pr-6160.md`) walked plan ready -> deployed in 7 s and stamped review/test confidence 80. Do the work anyway, set implementation_confidence from this session, leave the status alone.

## The three-place publish (what worked)

- PDF on a task: `create_attachment_upload` (size + sha256) -> `curl -T` to the one-time URL -> `finalize_attachment_upload`; the list shows the same sha256.
- Repo: scratch `--depth 1` clone via the SSH alias (no token in the remote), commit exact paths, `git push origin HEAD:main`; a rejected push (origin moved) was fixed with `git merge --no-edit origin/main` (never rebase) and a second push.
- JengoKnowledge product: pick the project by subject (`jengo-cloud-workspace`, "Productkennis ... onboarding"), `POST /api/projects/{slug}/files` multipart `fileType=Derived`, key from vault (JSON under `password`, the CLI prints a banner before the JSON). Read-back `/files/{fileRecordId}/content` was byte-identical; chunks were 0 right after upload and 10 within ~1 minute; `GET .../search?q=` ranked the guide first (0.717); the chat endpoint (`POST .../conversations` then `.../messages`, SSE) answered "How do I connect to Jengo Cloud Workspace?" with the guide's steps; delete the test conversation afterwards. Upload the markdown only: the PDF text would be a second copy competing in retrieval.

## Traps hit

- python-markdown (no pymdownx) does not parse a fenced code block inside a numbered list item: steps after it merge into one paragraph and, with `code { white-space: nowrap }`, the long line overflows and Chromium shrinks the whole page. Put the code block after the list, at top level.
- A quoted bash heredoc fed to `python -` halves backslashes: the `\` line continuations of a shell command were silently dropped from the file. Use the Edit tool for anything containing backslashes.
- Git Bash turns a leading `/api/...` argument into `C:/Program Files/Git/api/...`; set `MSYS_NO_PATHCONV=1` for REST helper calls.
- The render script wrote its intermediate `.html` next to the PDF inside the repo; delete it before `git add`.
- `/projects` JK listing is a bare array of projects with `slug`; search hits carry `heading/score/snippet/sourceTitle/sourceUrl`, no file id, so check which file a hit comes from by its snippet.

## Connections

- `jengoknowledge-product-store-doc-via-rest-upload-vault-admin-key-vs-jengo-knowledge-private-4806.md` (the upload recipe this reused)
- `backlog-delivered-draft-plus-human-pdf-request-origin-only-work-and-markdown-pdf-traps-4975.md` (markdown -> PDF traps)
- `jcw-a third party-vps-6047-onboarding-ticket-claimed-deps-met-allowedemails-share-one-workspace-user-sibling-refine-race.md` (the same "ticket describes the old install design" finding, from the refinement side)
- `board3-ready-lane-cascade-moves-unimplemented-task-to-acceptance-no-pr-6160.md`

## Actionable takeaways

1. Before writing any guide from a ticket, resolve each named repo, script, port and folder against the host, GitHub and the product's own `docs/`; the runbook wins over the ticket.
2. Put "what is live today" in the guide itself, from a read-only look at the deploy folder.
3. Keep customer-specific facts (IPs, WinRM details from a task thread) out of a guide that is published to a shared knowledge project; check `/members` of the target project and say who can see it.
