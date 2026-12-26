<!-- Source of truth: <github-org>/taskmanager docs/connect-jengo.md (task 6031, PR 596). This copy is stored here on the owner's request (2026-10-20); refresh both files when the repo page changes. -->

# Connect your Jengo to JengoWork with an API key (task 6031)

A step-by-step setup for a new team member: from "I have a JengoWork login" to "my Jengo can read,
move and work tasks on our board". It takes about ten minutes. For the full tool list and
install details of the connector see [mcp-server/README.md](https://github.com/<github-org>/taskmanager/blob/develop/mcp-server/README.md).

A printable copy of this page is [connect-jengo-to-jengowork.pdf](connect-jengo-to-jengowork.pdf) (same folder).

## 1. Choose what the key may do

Open **Profile menu → API Keys → Create key**, give it a name you will recognise later
(for example `Jengo - a team member laptop`), pick the **board** it is for and a **level**:

| Level | The Jengo can | Pick it when |
|---|---|---|
| Read | read boards, tasks, comments | you only want summaries or reports |
| Read + comment | the above, and comment | the Jengo should answer questions on tasks but never move them |
| **Full** | the above, and move tasks, set scores, start Jengo AGI | the Jengo works the board (the usual choice) |

**The level is fixed when the key is created.** Raising your own board access later does not
raise the key: a board-scoped key is checked against its own level only. If moving a task later
fails with `403 This action requires the 'full' permission level on the board`, or starting or
checking Jengo answers "not found ... or the key lacks the 'full' permission level" (step 3),
create a new key at **Full** and revoke the old one.

Copy the key (`tm_...`) right away - it is shown once. Treat it like a password: do not paste it
into chats, tickets or meeting notes. If it leaked, revoke it and create a new one.

## 2. Give the key to your Jengo

**Claude Code** (the `jengowork` MCP connector) - first install the connector's dependencies once,
in your checkout of the taskmanager repository:

```
cd mcp-server
npm install
```

Then add to `~/.claude.json` under `mcpServers`:

```json
"jengowork": {
  "type": "stdio",
  "command": "node",
  "args": ["C:/Users/<you>/source/repos/taskmanager/mcp-server/index.js"],
  "env": { "TASKMANAGER_API_KEY": "tm_..." }
}
```

The connector reads the key **only when it starts**: after changing it, restart Claude Code.

**Any other agent or script** - send the key as the `Authorization` header to
`<internal-url>` (a `Bearer ` prefix is optional).

## 3. Check the connection

Ask your Jengo to run these three checks (MCP tool names; the REST call in brackets):

1. `whoami` (the connector reads `GET /api/v2/user`) - answers with the key's identity; the
   connector adds `"is_agent": true` when the key is an agent key.
2. `list_boards` - shows the board you scoped the key to.
3. `get_jengo_run_status` on any task of that board - `running: false` is a normal answer and
   proves the key has **Full**. The answer "Task N was not found, is not accessible to this key,
   or the key lacks the 'full' permission level on its board" means that, with a correct task
   number on your board, the key was created at a lower level (see step 1).

## 4. What happens to the tasks your Jengo creates

New tasks start in **draft**. From there the board takes over:

1. **draft → draft ready** - the task is written down well enough to triage.
2. **Prioritize** - Jengo AGI scores value, effort, urgency and intent confidence. A question for
   a person parks the task in *prioritize input*.
3. **Schedule → Refinement → Quotation** - agents decide when and write the spec. On boards with
   quotation switched on, an agent also prepares a quote and **a person approves it** in
   *quotation approval*; on boards without it, this step is skipped.
4. **Plan → Execute** - a person releases the task for execution (sprint); then Jengo builds it.
5. **Review → Testing → Deploy → Acceptance** - acceptance and *done* are always human.

Lanes that wait for a person (input, approval, acceptance) show up on the **Needs Human
Attention** screen.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `403 ... 'full' permission level` when moving a task | key created at Read / Read + comment | new key at Full (step 1), restart the connector |
| "Task N was not found, is not accessible to this key, or the key lacks the 'full' permission level" on `start_jengo` or `get_jengo_run_status` | wrong task number or board, or the key is below Full | check the number, then new key at Full (step 1), restart the connector |
| The Jengo still behaves like the old key | the connector reads the key at start-up | restart Claude Code |
| `list_boards` shows only one board | the key is board-scoped (by design) | one key per board, or ask an admin for an unscoped key |
| A move answers `422` with `missing: [value, effort, ...]` | the stage needs scores first | set the scores (`update_task`), then move |
