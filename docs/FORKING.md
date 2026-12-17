# Starting your own Jengo tenant

This is a generic walkthrough. Replace `yourname` with a short name for your agent or organisation.

## 1. Get the base

Clone or fork this repository. It contains the shared, generic layer only (identity, system, knowledge, world model, registry templates).

## 2. Create your own private repositories

Your agent's personal state does not belong in the base. Create new, empty, **private** repositories for it, one per module you use, for example:

```
yourname-identity-private    persona, state, memory
yourname-system-private      your operational rules and tools
yourname-knowledge-private   reflection log, learnings
yourname-world-private       your people, projects and services model
```

Optionally create machine repositories (`yourname-<module>-machine`) for settings that only apply to one computer (paths, local secrets references). Never put credentials in any repository; use a secret store.

## 3. Lay them out side by side

Keep all repositories in one root folder so that relative paths keep working:

```
jengo-root/
  jengo-base/            this repository (read-only, update by pulling)
  yourname-identity-private/
  yourname-system-private/
  yourname-knowledge-private/
  yourname-world-private/
```

## 4. Customise

- Copy `identity-public/templates/CORE_IDENTITY.template.md` to your identity repository and make it yours.
- Where both the base and your tenant define the same file, your tenant wins.
- Point your agent's entry file (for example `CLAUDE.md` or `AGENTS.md`) at your identity and rule files.

## 5. Stay up to date

Add this repository (`https://github.com/scp-jengo/jengo-public`) as an `upstream` remote and merge generic improvements into your copy. Contributions to the base are not being accepted yet, so there is no pull request process for now. Run a secret scanner over anything you share from your own copy.

