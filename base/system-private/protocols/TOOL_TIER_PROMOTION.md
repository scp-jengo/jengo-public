# TOOL TIER PROMOTION - CLI -> script -> service

**Status:** ACTIVE | **Origin:** meeting 2026-09-23 (the owner asked for one standard cycle), JengoWork task 4007
**Registry:** `jengo-registry-machine/tools-registry.json` | **Validator:** `python tools/validate-tool-registry.py`

Jengo does most work as a manual agent session every time. This protocol says when a tool that
keeps coming back gets saved as a script, and when that script becomes a service other systems can call.

## The three tiers

| Tier | Form | Who starts it | Where it lives |
|---|---|---|---|
| 1 | **By hand**: a Jengo agent session does the steps each time | a person or the orchestrator, by starting a session | nowhere (prompt + judgement) |
| 2 | **Script**: the repeatable steps saved as a script, printing a machine-readable result | an agent, a person or a scheduler on this host | `jengo-system-private/tools/` (or the owning repo) |
| 3 | **Service**: an HTTP API behind an API key | another system or person, no Jengo session needed | default: a tool in the jengo-agi gateway (`/api/tools`, task 4008); own NSSM service only when it needs its own runtime (Wave, jengo-mcp) |

The judgement part of a job can stay Tier 1 while its mechanical part is Tier 2 or 3 (code review: the
PR pre-check is a script, the review itself is still a session). The registry records the highest saved form.

## When to promote

- **1 -> 2:** the same manual steps are done a **3rd time**. One observation is an anecdote, two is a coincidence.
  Save the steps as a script that prints JSON and exits non-zero on failure.
- **2 -> 3:** **another system or person needs it**, or it **must run unattended** (nobody can start a session for it).
  One of the two is enough. Not "it would be nice as an API".
- **Skip a tier** when the 2 -> 3 trigger is already true at the moment the 1 -> 2 trigger fires. The gateway tool
  is then the saved form (meeting analysis and trading went 1 -> 3 in task 4008).
- **Do not promote** just because it can be done. A Tier 2 script nobody else calls stays Tier 2.

## Tier 3 minimum

A Tier 3 entry is not done until all three hold (the validator checks them):

1. **Scoped key from the Vault**: one key per consumer, scoped to the tools it may call, loaded from the Vault at startup
   (never committed, never in a prompt). Minting a key is a human step.
2. **Rate limit** per key, with the number written down in the registry.
3. **Health check**: an unauthenticated URL that answers 200 when the service is up (jengo-agi: `/api/health`).

Also: the tool validates its own input strictly, treats whatever it reads (transcripts, PR text) as data, and
returns `{"error": ...}` JSON for failures. In the gateway, `ToolGatewayService` enforces auth, scope and rate limit for every tool.

## Never exposed

**Deploy and any destructive tool are never exposed through an API**: deploy or redeploy, deleting or purging data,
applying migrations, minting or rotating credentials. They stop at Tier 2 with `exposure: none`; a scheduler or the
orchestrator may still run the script (build agents do), under the existing deploy rules (orchestration deploy needs
the owner's explicit OK). Sending messages to people has its own gate (zero-tolerance rule 27, outbound send gate): treat it
as destructive for this purpose.

The validator refuses a registry where such a tool has an endpoint, an API-key exposure, or Tier 3.
A tool whose id contains `deploy`, `delete`, `purge`, `drop`, `wipe` or `migrat` must be marked `destructive: true`.

## The registry

One file, one entry per tool. Update it **in the same PR** that adds the script or the service.

| Field | Meaning |
|---|---|
| `id`, `name`, `description` | kebab-case id, short names |
| `tier` | 1, 2 or 3 (see above) |
| `destructive` | true for deploy and other destructive tools |
| `script` | `{repo, path}` of the saved form: a script, or for a gateway tool its implementation file; `null` only at Tier 1. The path must exist |
| `service` | what runs it (free text) or `null` |
| `endpoint` | full URL at Tier 3, else `null` (a planned endpoint goes into `next_step`) |
| `exposure` | `none` or `api-key` |
| `auth` | Tier 3 only: `{type: "api-key", scoped: true, key_source: "vault", rate_limit_per_minute, health_check}` |
| `next_step` | the one thing that would promote it (the trigger to watch), or why it stays put |
| `tracking_task` | JengoWork task number, or `null` |

Repo roots: `jengo-system-private` and `jengo-registry-machine` resolve from where the validator and the registry file
sit (so a worktree validates itself); other repos come from the registry's `repos` map or `JENGO_REPO_ROOT_<NAME>`.

## Validator

```
python tools/validate-tool-registry.py [--registry PATH] [--online]
python -m unittest tests.test_validate_tool_registry
```

Exit 0 = valid, 1 = invalid (every problem is listed), 2 = usage error. It fails on: a script path that does not exist,
a Tier 2 or 3 entry without a script, a Tier 3 entry without key auth / vault / rate limit / health check,
an exposed or Tier 3 deploy or destructive tool, and inconsistent tier / endpoint / exposure combinations.
`--online` also calls each Tier 3 endpoint without a key (must answer 401 or 403 JSON, not a redirect, 404 or an SPA 200)
and its health check (must answer 200).

## Promotion checklist

**1 -> 2:** script prints JSON, exits non-zero on failure, changes nothing it does not say it changes; registry gets
`script`, tier 2 and a `next_step` naming the 2 -> 3 trigger; validator green.

**2 -> 3:** pick the gateway (default); add the tool class and its scope; ask a human to mint the key; registry gets
`endpoint`, `exposure: api-key` and the `auth` block; `--online` green; tell the consumer how to call it.

## Applied

Meeting analysis and trading signal are Tier 3 (task 4008, jengo-agi PR #212). Code review has its first Tier 2 script,
`tools/review-precheck.ps1 -Repo -Pr` (task 4007). Deploy stays Tier 2 and internal. See the registry for the current state.
