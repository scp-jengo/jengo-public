# Installing Jengo (for outsiders)

The short way: tell your AI "Install Jengo from https://github.com/scp-jengo/jengo-public". It follows the README and sets everything up for you. This document is the detailed reference for you and your AI.

This guide sets up the public base of Jengo and a tenant layer of your own on top of it. You need `git`, an editor, and a coding agent (for example Claude Code or Codex). Windows, macOS and Linux all work; PowerShell scripts in `system-public/tools` are Windows-oriented, the Python code is portable (Python 3.10 or newer).

## Automatic install (recommended)

`jengo.py` does steps 2 to 4 below for you and keeps the result healthy:

```
python jengo-public/jengo.py install --tenant acme --name "Acme" --type organization --agent both --with-base
python jengo-public/jengo.py doctor     # check the installation (paths, placeholders, hook, secrets)
python jengo-public/jengo.py update     # pull the base; warns when you override a file that changed
python jengo-public/jengo.py scan PATH  # secret scan (also runs as a git pre-commit hook in your layer)
```

It never overwrites files you already have: an existing `CLAUDE.md` is kept and the new version is written as `CLAUDE.md.jengo-new`. `--with-base` also points your agent at the optional extras in `base/` (more rules, skills, tools, curated lessons). The manual steps below remain the reference for what is created and why.

## Manual steps

## 1. Get the base

```
git clone https://github.com/scp-jengo/jengo-public jengo-public
```

Pick a Jengo root folder, for example `~/jengo` or `C:\jengo`, and put the clone there.

## 2. Create your tenant layer

Choose a tenant name without hyphens (a person or organisation, for example `acme`). Create two empty repositories on your own account or server:

- `jengo-acme-private` for your evolving identity, private knowledge and settings
- `jengo-acme-public` (optional) for what you want to share

Add a machine repository (for example `jengo-acme-laptop`) only when a machine needs settings of its own. Name rule: `jengo-<tenant>[-<group>]-<scope>`, scope is `public`, `private` or the machine name.

## 3. Lay out the folders

Inside the root, give each module a folder. The simplest layout copies the base modules as they are and adds your own:

```
<root>/jengo-public/            this repository (read-only for you; update by pulling)
<root>/jengo-acme-private/      your repository: identity, state, knowledge, logs
<root>/jengo-acme-laptop/       optional: machine-specific settings
```

Copy `identity-public/templates/CORE_IDENTITY.template.md` into your private repository as `CORE_IDENTITY.md` and edit it to describe your agent and your situation. Do the same for the other templates you need (inheritance chain, contribution policy, context state). Files in your tenant repository override files with the same path in the base.

## 4. Connect your agent

Create the entry file your agent reads at session start (`CLAUDE.md` for Claude Code, `AGENTS.md` for Codex) in the root or in your private repository. Tell it to read, in this order:

1. the bootstrap/startup protocol of the base (`identity-public/protocols/STARTUP_PROTOCOL.md`)
2. your `CORE_IDENTITY.md`
3. the hard-stop rules (`system-public/rules/`)
4. the lessons and registry you want it to use

Keep this entry file short; it is only a pointer.

## 5. Register your repository (coming soon)

Registering your tenant repository in the Jengo registry (a shared overview of tenants and their repositories), so that it can be synced with the base and with other tenants, is planned but not available yet. Until then keep your repository private and pull the base regularly.

## 6. Work safely

- Work in git worktrees or branches, not directly in the base clone.
- Never put credentials, tokens, personal data or client data into a public repository. Keep secrets in a password manager or environment variables.
- Run a secret scanner (for example `detect-secrets` or `gitleaks`) before every push to a public repository.
- Review the constitutional files (identity, rules) before you trust an agent with real systems; they are the contract your agent works under.

## 7. Optional parts

- `starter/`: copy to a new folder to start a small web application (`docker compose up`). Configure your own authentication provider in its configuration; the sample settings contain placeholders only.
- `tools/mcp-template`: add an MCP server to an ASP.NET application.
- `system-public/src`: a Python reference implementation (agents, policy, constitutional checks, verification). Install with `pip install -r system-public/requirements.txt` and run the tests with `pytest`.

## Updating

Pull the base regularly. Your tenant repository keeps your own changes separate, so updates to the base never overwrite your identity or your data.

## Contributions

Contributions to the base are not being accepted yet. Keep your tenant changes in your own repository.
