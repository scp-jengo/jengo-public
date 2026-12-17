# Lessons from moving to a tenant repository model

Context: Jengo moved from one repository per module and layer to one repository per tenant and scope (`jengo-<tenant>[-<group>]-<scope>`, scope = public, private or machine).

1. **Name by tenant and scope, not by module.** A person, a company and the base are all tenants. Each has a private repo, optionally a public one, and machine repos for machine-specific settings. A group without its own files (for example servers) is only a label, not a repo.
2. **Launchers must fall back for identity files.** A machine repo may not hold `BOOTSTRAP.md`. The launcher should look in the machine repo first, then in the shared identity location, and fail with a clear message only when neither has it.
3. **In-memory safety state outlives the cause.** A circuit breaker that tripped on a missing repo kept blocking dispatch after the path was fixed. Fix the cause, then reset the breaker (restart or a reset endpoint) and check the first dispatch.
4. **Never leave tokens in a git remote URL.** Use a credential helper or an auth header per command. Scan remotes of deployed machines when rotating credentials.
5. **Store references, not secrets, in registries.** A registry may hold `vault <project>/<credential>` as the token reference and never the token itself.
6. **Publish a clean base, not a cleaned history.** Build the public repo from audited files with a fresh history, run secret scanning before and after, and turn on secret scanning and private vulnerability reporting once it is public.
7. **Re-sign constitutional files.** Files whose hash is signed (identity, zero-tolerance rules) must be re-signed by their owner after sanitising before they count as verified.
8. **Do the cutover in steps.** Keep old layer repos until sessions stop writing to them, then archive. Record open decisions as tasks instead of leaving them in a chat.
9. **Registration is planned.** A Jengo registry that lists tenant repositories and keeps them in sync with the base is coming soon.
