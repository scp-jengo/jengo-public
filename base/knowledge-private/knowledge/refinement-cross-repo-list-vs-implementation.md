---
title: ClickUp Refinement — list-mapped repo vs. implementation repo
source: refinement of task 869d7xtkg ("implement free-web-search") in SEO God list, body redirects to Hazina
type: pattern
date_integrated: 2026-05-10
tags: [clickup-refinement, cross-repo, framework-consumer, hazina, seo-god]
relevance_to_jengo: list→repo mapping in clickup-refinement.md assumes the task's repo equals the list's mapped repo; but when the list is a *consumer* of a framework and the body says "implement in <framework>", the actual implementation repo is the framework, not the consumer.
---

# Cross-repo task: list-mapped repo ≠ implementation repo

## The pattern

Task `869d7xtkg` ("implement free-web-search") is filed in the **SEO God** list (`901215927087` → `owner/seo-god`). The body says:

> this system should be used for doing websearch.
> That websearch method should probably be implemented in hazina and then be used from hazina

So the work lives in **Hazina** (`owner/Hazina`, `src/Tools/Services/WebSearch/`), not in seo-god. SEO God consumes Hazina as a framework.

## Why the existing skill is silent on this

`skills/clickup-refinement.md` Phase 1 says:
> From the response, extract `list.id`. Map list → repo via `internal.yaml` (`clickup_id`).

The mapping is single-valued. There is no rule for "task body explicitly says implement in different repo." Without an explicit check, an agent could:
- spec the change in the wrong repo (the consumer), or
- generate frontend specs (because seo-god has frontend) when the framework doesn't.

## Detection signal

In Phase 1, after `list.id` resolution, scan the task body for phrases like:
- "implement(ed) in <project>"
- "should be implemented in <project>"
- "in <project> and used from"
- "in our <framework> and consumed by"

When such a phrase names a different `internal.yaml` project, the **implementation repo** is the named one, not the list's mapped one. `Repo:` line in the refined description points at the implementation repo. The list-mapped consumer becomes a downstream caller in the lead paragraph (e.g. "Consumed by SEO God via `HazinaSearchService`").

## Companion signal — framework projects in `internal.yaml`

Frameworks are recognizable in `internal.yaml` by `type: Framework` (Hazina) or by being named as `framework_path` of another project (Hazina is `framework_path` of client-manager). When the task body redirects to a Framework-typed project, this pattern almost always applies.

## Worked example

- list.id = `901215927087` (SEO God) → mapped repo `owner/seo-god`
- body redirects to "hazina" → look up `name: hazina` in `internal.yaml` → `owner/Hazina`, `local_path: C:\Projects\hazina`
- refined `Repo:` line = `owner/Hazina (develop)`, NOT seo-god
- Frontend Requirements = "None. Backend framework." (because Hazina has no UI; the consumer might, but this task doesn't touch it)

## Behavioral implication

In the refinement skill's Phase 1, after mapping, run a body-scan for redirects. If detected, swap the `Repo:` target and add a one-line caller note. The lead paragraph names both: implementation repo for the dev, consumer name for context.
