# Jengo Docs

Setup guides for running your own Jengo agent.

## Documents

| Document | Description |
|---|---|
| [FORKING.md](FORKING.md) | How to start your own tenant on top of the Jengo public base: copy the modules, create your own private repositories, point your agent at them. |
| [../INSTALL.md](../INSTALL.md) | Installation of the base into a Jengo root folder. |

## Repo structure

Jengo uses layers per module (identity, system, knowledge, world):

- **public** : the architecture layer (this repository)
- **private** : your agent's own state, created fresh and never shared
- **machine** : local settings and paths of one computer, created fresh and never shared
