# base/

Optional extras for your agent, derived from the maintainers' private modules with personal, client and team-specific content removed or rewritten to generic text (`GENERIC_BASE_REPORT.md` lists what was kept and dropped).

- `system-private/`: more rules, skills, tools, protocols and workflows. Skills and tools are loaded on demand.
- `system-machine/`: machine/runtime layer (startup scripts, services). Windows-oriented in parts.
- `knowledge-private/`: engineering lessons (only lessons with working code or commands), design-engine, patterns.
- `identity-private/`, `identity-machine/`: identity background and startup material.

Enable them with `python jengo.py install --with-base ...`; your agent then gets pointers to them. Do not edit files here; override by adding a file with the same relative path in your own tenant repository.
