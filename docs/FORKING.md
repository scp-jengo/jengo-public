# Starting your own Jengo tenant

This is the manual walkthrough. The quick way: tell your AI "Install Jengo from https://github.com/scp-jengo/jengo-public" and it follows the [README](../README.md). Use this document when you want to do it step by step or to check what your AI did.

A **tenant** is a person or an organisation that owns a layer of Jengo on top of the shared base. Choose a short tenant name without hyphens (for example `acme`). Replace `acme` below with yours.

## 1. Get the base

Clone this repository. It contains the shared, generic layer only: identity, system, knowledge, world model and registry templates. Treat your clone as read-only and update it by pulling.

```
git clone https://github.com/scp-jengo/jengo-public jengo-public
```

## 2. Create your own repositories

Your agent's personal state does not belong in the base. Create new, empty repositories on your own account or server. They follow the naming rule `jengo-<tenant>[-<group>]-<scope>`:

```
jengo-acme-private     your evolving identity, private knowledge, people and project data, logs (private)
jengo-acme-public      optional: what you want to share with the outside world
jengo-acme-laptop      optional: settings that only apply to one machine (paths, references to local secrets)
```

`private` is for your own team and holds your agent's state. Add a machine repository only when a machine needs settings of its own; use a group in the name when you have several (`jengo-acme-servers-production`). `public` and `private` are reserved words and may not be used as machine or group names. Never put credentials in any repository: use a password manager, a vault or environment variables, and store only references.

## 3. Lay them out side by side

Keep the repositories in one root folder so that relative paths keep working:

```
<root>/jengo-public/          this repository (read-only, update by pulling)
<root>/jengo-acme-private/    your repository: identity, state, knowledge, logs
<root>/jengo-acme-laptop/     optional: machine-specific settings
```

## 4. Build your agent

- Copy `identity-public/templates/CORE_IDENTITY.template.md` into your private repository as `CORE_IDENTITY.md` and describe your agent: name, purpose, values, tone. Write your own `persona.md`, modelled on `identity-public/persona.md`.
- Fill the other templates you need (`inheritance-chain.template.yaml`, `CONTRIBUTION_POLICY.template.yaml`, `consciousness-context.template.json`).
- Where both the base and your tenant define the same file, your tenant wins. Identity state, logs and people data are always your own and are never taken from the base.
- Create the entry file your agent reads at session start (`CLAUDE.md` for Claude Code, `AGENTS.md` for Codex) in the root or in your private repository. Keep it short: it points to the startup protocol, your identity and the hard-stop rules in `system-public/rules/`.

The README explains which parts of the base to pick and in which order.

## 5. Stay up to date

Pull this repository regularly (`git pull` in `jengo-public`). Because your changes live in your own tenant repository, updates to the base never overwrite your identity or your data.

Registering your tenant repository in the Jengo registry (a shared overview of tenants and their repositories), so that it can be synced with the base and with other tenants, is planned but not available yet (coming soon). Contributions to the base are not being accepted yet, so there is no pull request process for now. Run a secret scanner over anything you share from your own repositories.
