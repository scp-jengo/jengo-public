# ClickUp workspace cleanup (task 1544): owner-only action, GET /team gives the list, human executes

**Task:** JengoWork 1544, "Clean up external users in ClickUp now that the boards moved to JengoWork". Dispatched 2026-10-17 as todo, ended at `needs input`. No code, no PR.


## Why an agent cannot do it
1. Only the workspace owner (`role` 1) or an admin can remove people or change roles. the owner is `role` 3 (Member), so even his own key cannot do it.
2. "Message sent to the owner" is an external-person message. WhatsApp rule 27: agents message the owner only; team nudges go through a task comment that the owner forwards.
3. Removing a user is hard to undo (guest access to all 50 lists is lost), so it stays a human decision.

## Reusable: how Jengo provides the list (read-only, no side effects)
`python <jengo-root>/jengo-system-private/tools/vault-api.py get clickup` gives the working personal key (44 chars). Then:

    curl -s -H "Authorization: <key>" https://api.clickup.com/api/v2/team

returns every workspace with `members[].user` carrying `role`, `last_active` (epoch ms) and `members[].invited_by`.

Role codes seen on 2026-10-17: `1` owner, `3` member, `4` guest (an admin is presumably `2`, not seen). `last_active` null = never logged in. That is enough to build the "list external users + who is still active" step of the task, and to re-verify after the human acts.

Two workspaces exist: a partner workspace (owned by an external person) and the owner's own workspace. Part of the cleanup, for example two guest accounts in the second workspace, the owner can do himself without the other owner. Check which workspace owns each person before drafting the ask.

## Trap hit this session
Running `python <jengo-root>\...\vault-api.py get taskmanager` from the Bash tool (Git Bash) returned an EMPTY key: the backslashes are eaten, python fails quietly, and the shell variable is empty. The curl then returns an empty body and the first json.load fails with `Expecting value: line 1 column 1`. Use forward slashes in Git Bash (`python "C:/projects/.../vault-api.py" get taskmanager`) and check `${#KEY}` before using it. Related: bash-tool-quoted-heredoc-halves-backslashes (memory).

## Routing used
HUMAN-INPUT format comment (one-line ask first, English draft message for the owner plus live roster inside `<details>`), then `PUT status=needs input`; read back on a fresh GET (status and comment both confirmed). The actual recipient list: the three accounts to remove, the owner to Admin.

## Connections
- clickup-appsettings-key-revoked-vault-api-is-source-of-truth.md (where the working ClickUp key lives)
- clickup-to-jengowork-board-migration-playbook.md (the migration this cleanup follows)
- jengo-outbound-email-send-gate (memory): same principle, agents draft, the owner sends
