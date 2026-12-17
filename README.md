# Jengo (public base)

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
| `docs/` | Fork and onboarding documentation |

## Tenant model

Jengo is layered. A **tenant** owns a layer: a person or an organisation. `jengo` itself is the base tenant, and every other tenant builds on top of it. Each tenant may have a `public` and a `private` repository and optionally machine-specific repositories (for example a laptop or a server):

```
jengo-public, jengo-private                 the base tenant
jengo-<tenant>-public, jengo-<tenant>-private   a tenant layer on top of the base
jengo-<tenant>-<machine>                    machine-specific settings of that tenant
```

Rules of thumb:

- The base provides defaults. A tenant overrides what it needs; where both define the same file, the tenant wins. Identity state, logs and people data are always the tenant's own and are never taken from the base.
- The base identity is a starting point. At installation and during use, a tenant's identity evolves to its own situation and is stored in the tenant's own repository, never back in the base.
- Public repositories hold only content that is safe for the outside world. Private repositories are for the tenant's own team. Machine repositories hold only what is specific to one machine.
- `public` and `private` are reserved words: a machine or group name may not use them.

## Quick start

See [INSTALL.md](INSTALL.md). In short: clone `https://github.com/scp-jengo/jengo-public`, copy the modules you need into a Jengo root folder, create your own tenant repository next to it, and point your agent's entry file (for example `CLAUDE.md` or `AGENTS.md`) at the identity and rule files.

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
