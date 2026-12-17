# Jengo Docs

Setup guides for running your own Jengo agent.

## Documents

| Document | Description |
|---|---|
| [FORKING.md](FORKING.md) | How to start your own tenant on top of the Jengo public base, step by step: create your own repositories, lay them out, build your agent, stay up to date. |
| [../INSTALL.md](../INSTALL.md) | Installation of the base into a Jengo root folder. |

## Repo structure

Jengo is layered by tenant. A tenant is a person or an organisation; `jengo` is the base tenant and every other tenant builds on top of it. Repositories are named `jengo-<tenant>[-<group>]-<scope>`:

- **`jengo-public`** : the shared base (this repository)
- **`jengo-<tenant>-private`** : your agent's own state (identity, knowledge, people, logs), created fresh and never shared
- **`jengo-<tenant>-public`** : optional, what you choose to share
- **`jengo-<tenant>-<machine>`** : optional, local settings of one computer, created fresh and never shared
