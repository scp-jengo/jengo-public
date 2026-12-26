# TaskManager (JengoWork) production DB lives on a remote server, not the dev box — writes need SSH

## The trap

The production host resolves to a shared remote Windows server (the same
box that hosts other test deploys) — **not** this local dev machine. Any tool that writes
directly to a local SQLite `--db <path>` argument (e.g.
`TaskManager.Import`) only ever touches a throwaway local file unless you actually get the
bytes onto that remote box and run the tool there. There is no shared filesystem mount; a
naive `dotnet run ... --db <prod-db-path>` executed locally silently
creates a new, empty local db at that path instead of touching production — no error, just the
wrong file.

## What already exists for this

`C:\buildagents\taskmanager\scripts\server\build-agent.py` is the working reference: it
connects via `paramiko` (already installed, `pip show paramiko` confirms v5.0.0 on this host)
using SSH creds from the vault.
It uses `ssh.exec_command()` for PowerShell one-liners and `ssh.open_sftp()` for file transfer.
The live TaskManager db sits in a data folder outside the app folder on that server.

**Windows SSH command gotcha** (also noted in build-agent.py's own comments): strings sent
over `exec_command` turn `\t` into a literal TAB — a Python f-string built with `\` path
separators inline in a one-off `-c` shell call mangles paths like
`C:\temp\tm_import` → `C:    emp\m_import`. Always write the remote command to a `.py` script
file with raw strings (`r"..."`) and run that file, rather than composing the command inline in
a Bash `-c` argument.

## Working pattern for a one-off remote write (no existing deploy pipeline needed)

1. `dotnet publish <project> -c Release -r win-x64 --self-contained true -o <local folder>`
   (self-contained because the target server has no .NET SDK, only whatever IIS/ASP.NET runtime
   the deployed app itself needs).
2. Zip it locally (`Compress-Archive`).
3. A small paramiko script: `sftp.put()` the zip to a task-ID-stamped temp dir on the remote
   box, `Expand-Archive` it remotely via `exec_command`, then run the exe remotely with any
   needed secret passed as an inline `$env:VAR='...'` in the same PowerShell command (avoids
   needing `vault-api.py`/Python present on the remote box at all).
4. Clean up the remote temp dir afterward (`Remove-Item -Recurse -Force`) — it's a shared
   production box other sessions' build-agents also write to.

Confirmed working end-to-end for [[jengowork-import-clickup-boards-task5]]: dry-run locally
first (validates the ClickUp-side plan, zero risk), then dry-run again on the *remote* box
(confirms the live db path exists, still zero writes), then the real run, then a second real
run to confirm idempotency (0 created / all skipped) before trusting "re-run doesn't
duplicate" as verified rather than assumed.

## Reuse

Any future JengoWork/TaskManager task needing a real write against the live database — not
just this importer — hits the same trap. Check `nslookup <the app's hostname>` against known
dev-box IPs before assuming a `--db`/`--path` CLI flag can be pointed at production locally.
