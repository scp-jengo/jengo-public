# Jengo (public base)

## Quick start (local install, 3 commands)

You need `git`, Python 3.10+ and a coding agent (Claude Code, Codex or similar).

```
git clone https://github.com/scp-jengo/jengo-public ~/jengo/jengo-public
python ~/jengo/jengo-public/jengo.py install --tenant yourname --name "Your Name" --with-base
python ~/jengo/jengo-public/jengo.py doctor
```

On Windows you can use `.\install.ps1 --tenant yourname`, on macOS/Linux `./install.sh --tenant yourname`.

This creates your own private layer `jengo-yourname-private` (identity, state, knowledge, logs, rule overrides; with git and a secret-scan pre-commit hook) and a short `CLAUDE.md` / `AGENTS.md` that makes your agent start every session with the right identity, rules and hard stops. Open your agent in `~/jengo` and it picks it up by itself. Keep `jengo-public` read-only and update it with `python jengo-public/jengo.py update`. Details: [INSTALL.md](INSTALL.md).

## Install

Give your AI (Claude Code, Codex or another coding agent) this instruction:

```
Install Jengo from https://github.com/scp-jengo/jengo-public
```

That is all you need to do. Your AI reads this README and sets Jengo up in your own system, in whatever way fits your tools. The rest of this section is written for the AI.

### Instructions for the AI

You are installing Jengo for a person or an organisation (the user). Read this README first, then [INSTALL.md](INSTALL.md) for the details. Ask the user before you create repositories, install hooks or change their settings.

1. **Get the base.** Clone this repository into a Jengo root folder (for example `~/jengo` or `C:\jengo`). Treat the clone as read-only: update it by pulling, never edit it in place.
2. **Choose the modules to use.** Copy or reference only what the user needs:
   - `identity-public/`: the generic base identity, protocols and the templates for an identity of your own. Use it.
   - `system-public/`: rules (read the zero-tolerance rules first), skills, protocols, workflows and tools. Use it. `src/` is an optional Python reference implementation.
   - `knowledge-public/`: generic lessons and research. Recommended.
   - `world-public/` and `registry-public/`: schemas and templates for people, organisations, projects and services. Use them to start the user's own world model and registry.
   - `consistency-machine/`: self-check for contradictions between loaded modules. Optional.
   - `starter/` and `tools/`: example application and an MCP template. Only if the user asks for them.
3. **Wire it into your own system.** Give your agent an entry file it reads at session start (`CLAUDE.md`, `AGENTS.md` or the equivalent) that points to the startup protocol, the identity and the hard-stop rules. Adapt file locations, hooks and skills to how you work; keep the meaning of the rules intact.
4. **Create the user's own repository.** Do not store personal data, state or logs in the base. Create a tenant repository for the user, named `jengo-<tenant>-private` (and optionally `jengo-<tenant>-public` for what they want to share), where `<tenant>` is a person or organisation name without hyphens. Add a machine repository (for example `jengo-<tenant>-laptop`) only if a machine needs settings of its own. The identity evolves to the user's situation and is stored there. Files in the tenant repository override files with the same path in the base.
5. **Register your repository in the Jengo registry (coming soon).** The Jengo registry is the shared overview of tenants and their repositories (private, public, machine). Registering your tenant repository there lets it be synced with the base and with other tenants. This service is not available yet. Until it is, keep your own repository private, pull this base regularly, and tell the user that registration will follow.
6. **Stay safe.** Never put credentials, tokens, personal data or client data in a public repository, run a secret scanner before every push, and work in branches or worktrees.


### How to navigate this repo and build your own agent

Do not copy everything. Build up from a small core, and read the `README.md` and `manifest.yaml` of a folder before you use it. Work in this order:

1. **Understand what an identity is.** Read `identity-public/README.md`, `identity-public/CORE_ARCHITECTURE.md` and `identity-public/persona.md`. The persona is the example: it shows how one agent's character, communication style and traits are written down. The principle is that the identity lives in files, not in the model, so it survives between sessions.
2. **Design the personality of the user's agent with the user.** Ask the user for: a name, the agent's purpose and domain, its values, its tone (direct or gentle, short or thorough, humour or none), what it may decide alone and what needs approval, and who the user is. Then write the agent's own files in the user's tenant repository, never in the base:
   - `CORE_IDENTITY.md` from `identity-public/templates/CORE_IDENTITY.template.md`
   - an own `persona.md`, modelled on `identity-public/persona.md` but with the user's agent's character
   - `inheritance-chain.yaml` from `identity-public/templates/inheritance-chain.template.yaml` (what it inherits from the base, what it overrides)
   - `CONTRIBUTION_POLICY.yaml` from the matching template (what may flow back to a shared layer)
   - `consciousness-context.json` from `identity-public/templates/consciousness-context.template.json` (current state, updated each session)
3. **Pick the behaviour from `identity-public/protocols/`.** Start with `STARTUP_PROTOCOL.md` (how a session begins), `COMMUNICATION.md`, `ANTI_SYCOPHANCY.md` and `IDENTITY_INHERITANCE.md`. Add `CHARACTER_CHAIN.md`, `CONSTITUTIONAL_AI.md`, the `ethics/` and `cognitive-systems/` documents and the other protocols when the user wants that depth. Use `identity-public/startup/system-prompt-template.md` and the scripts in `system-public/startup/` as examples of how to assemble the session prompt for your agent host.
4. **Take the rules before the skills.** From `system-public/rules/` use `ZERO_TOLERANCE_PATTERN.md`, `verification-first.md`, `GIT_SAFETY.md` and `seven-principles.md` as the hard limits, and `danger-patterns.json` and `hook-patterns.json` with `system-public/engine/wishmaster_hook.py` if your host supports hooks. Then add what the user needs from `system-public/skills/`, `system-public/protocols/` and `system-public/patterns/` (reusable skills and lessons about how to work). Skip anything that does not fit the user's stack.
5. **Start knowledge and a world model of your own.** Use `knowledge-public/lessons`, `best-practices` and `templates` as a head start and keep new lessons in the user's own knowledge repository. Use `world-public/schemas`, `templates` and `examples` to describe the user's people, organisations, projects and services, and `registry-public/` for the list of systems and agents. Put personal and client data only in the user's private repositories.
6. **Test the result.** Start a fresh session with the entry file, let the agent read its own identity and rules, and check that it answers in the character the user chose. Run `consistency-machine/` if you want to check the loaded modules for contradictions.

Keep the first version small: identity, the rules, the startup protocol and one or two skills. Add more as the user's work calls for it, and record what you changed in the user's own repository.

---

Jengo is a framework for running a persistent, self-improving AI agent as a collaborator: an identity that survives between sessions, a rule set it must obey, a body of knowledge it learns from, a model of the world it works in, and a registry of the systems around it. It was designed and written by Martien de Jong and is built around coding agents such as Claude Code, but the files are plain Markdown, YAML and scripts that any agent can read.

This repository is the **public base** of Jengo (the tenant `jengo`, scope `public`). It holds only what is meant to be shared: the generic identity and architecture, the generic system (rules, skills, protocols, patterns, tools), generic knowledge (lessons, research), a world model without personal or client data, and registry templates. Everything personal, client-related or machine-specific lives in other repositories and is not part of this one.

The repository lives at <https://github.com/scp-jengo/jengo-public>. Credits and thanks are in [CREDITS.md](CREDITS.md).

## Status

This is the first version of the public base. It is maintained as a reference and a starting point.

## Layout

| Folder | What it contains |
|---|---|
| `identity-public/` | The generic base identity: persona, core architecture, protocols (communication, anti-sycophancy, character chain, startup), cognitive systems, ethics, schemas and templates for an identity of your own |
| `system-public/` | The operating layer: rules (zero-tolerance, verification-first), skills, protocols, workflows, design and coding patterns, agents, hooks and tools, plus a Python reference implementation of agents, policy and verification (`src/`) |
| `knowledge-public/` | Generic knowledge: lessons learned, research, frameworks, best practices, templates for contributing knowledge |
| `world-public/` | The world model without personal or client data: schemas, templates and patterns for people, organisations, projects, services and claims |
| `registry-public/` | Templates for the registry of projects, services and agents |
| `starter/` | A small .NET plus React starter application that follows Jengo conventions |
| `consistency-machine/` | The self-check that compares the loaded modules for contradictions |
| `tools/` | Stand-alone tools: `mcp-template` (a template for adding an MCP server to an ASP.NET app) |
| `docs/` | Step-by-step guide to starting your own tenant ([FORKING.md](docs/FORKING.md)) |

## Tenant model

Jengo is layered. A **tenant** owns a layer: a person or an organisation. `jengo` itself is the base tenant, and every other tenant builds on top of it. Each tenant may have a `public` and a `private` repository and optionally machine-specific repositories (for example a laptop or a server):

```
jengo-public, jengo-private                 the base tenant
jengo-<tenant>-public, jengo-<tenant>-private   a tenant layer on top of the base
jengo-<tenant>[-<group>]-<machine>          machine-specific settings of that tenant (for example jengo-acme-laptop)
```

Rules of thumb:

- The base provides defaults. A tenant overrides what it needs; where both define the same file, the tenant wins. Identity state, logs and people data are always the tenant's own and are never taken from the base.
- The base identity is a starting point. At installation and during use, a tenant's identity evolves to its own situation and is stored in the tenant's own repository, never back in the base.
- Public repositories hold only content that is safe for the outside world. Private repositories are for the tenant's own team. Machine repositories hold only what is specific to one machine.
- `public` and `private` are reserved words: a machine or group name may not use them.

## Quick start

Follow the **Install** section at the top and [INSTALL.md](INSTALL.md).

## Glossary

- **Wishmaster:** the name of a safety hook that runs before a tool call. It scans the call for risky patterns (destructive commands, hardcoded credentials, bypassing human oversight) and asks for confirmation when the severity is high. See `system-public/engine/wishmaster_hook.py` and `system-public/engine/danger_scan.py`. The name refers to the wish that is granted to the letter and not the intent.

## Safety

The public base must stay free of credentials, personal data, client data and live infrastructure identifiers. Before you share anything from your own copy, run a secret scanner over it. Contributions to this repository are not being accepted yet. To report a security problem, see [SECURITY.md](SECURITY.md).

## Licence

Copyright 2026 Martien de Jong. Contributors are credited in [CREDITS.md](CREDITS.md).

Two licences apply, depending on the kind of content:

- **Code and configuration: [Apache License 2.0](LICENSE)** (see also [NOTICE](NOTICE)). This covers every source or script file (for example `.py`, `.ps1`, `.cs`, `.js`, `.ts`, `.tsx`, `.bat`, `.sh`), project and build files (`.csproj`, `package.json`, `Dockerfile`, `docker-compose.yml`, `Makefile`), machine-readable rule, schema and configuration files (`.json`, `.yaml`, `.yml`, `.toml`) and code blocks inside Markdown documents. In practice that is the `starter/` application, `tools/`, `consistency-machine/` and the executable parts of `system-public/` (`src/`, `engine/`, `tools/`, `startup/`, `tests/`, `rules/`).
- **Text and documentation: [Creative Commons Attribution 4.0 International](LICENSE-docs).** This covers prose in Markdown and HTML documents: identity, knowledge, world and registry documents, protocols, lessons, skills and guides. Please credit "Jengo, Martien de Jong" and link to this repository.

If a file is not clearly one or the other, treat it as code if a computer runs it and as text if a person reads it.

Where a file states its own licence, that statement applies to that file.

The name "Jengo" and any Jengo logos are not covered by these licences. You may say that your work is based on Jengo or compatible with it, but please do not present a derived project as the official Jengo.
