---
title: A vague "looks crap" UI ticket needs realistic seed data before a screenshot means anything — not just any local render
source: JengoWork task 465 (board 3, TaskManager, "interface for a task looks crap")
type: pattern
date_integrated: 2026-08-18
tags: [taskmanager, jengowork, refinement, playwright, markdown, ui-verification, dogfooding]
relevance_to_jengo: extends taskmanager-local-dev-bypass-auth-playwright-verification.md and vague-visual-polish-feedback-vs-prior-hard-constraint-869egbvmb.md — the missing step in both is *what data* to render, not just *that* you render it
---

# Vague UI complaint refinement: seed data that matches real usage, not placeholder text

## Core Claims

1. A backlog ticket with zero detail beyond "interface for a task looks crap" is not
   automatically a `needs input` dead end. On a repo with a known local dev-bypass +
   Playwright recipe (`taskmanager-local-dev-bypass-auth-playwright-verification.md`), a
   real screenshot of the actual page can ground the complaint into a concrete, buildable
   spec — but only if the seed data used to populate the screen resembles what a real user
   actually sees, not generic placeholder text.
2. The decisive move here was seeding the test task's description with the EXACT Markdown
   format the `clickup-refinement` skill itself produces (`**Problem:**`, `**Solution:**`,
   `- [ ]` Done-when checklist) rather than a plain sentence or lorem ipsum. A plain-text
   description would have rendered fine in the plain `<textarea>` the app uses and shown
   nothing wrong — the bug (raw markdown syntax displayed literally: `**Problem:**` and
   `- [ ] ...` visible character-for-character) only appears with realistic content. Since
   this exact refinement pipeline is what populates ~100% of real task descriptions on this
   board, the seed data wasn't a guess — it was dogfooding the system's own actual output
   shape back into itself.
3. General principle: when grounding a vague visual/UX complaint via a live screenshot,
   don't seed with arbitrary sample data — seed with data shaped like what the *actual*
   production content generator for that field produces. The gap between "renders fine with
   toy data" and "breaks with real data" is often exactly the bug being reported.

## Architecture / Mechanism

Recipe used (extends the existing dev-bypass doc): `npm run build` in `frontend/`,
`ASPNETCORE_ENVIRONMENT=Development dotnet run --urls http://localhost:<free-port>` with
`ConnectionStrings__Default` pointed at a throwaway SQLite file (isolated from any sibling
session's dev instance — port + DB both scratch), then seeded via the REAL API using the
`Auth:DevUser` cookie: `POST /api/boards` (auto-creates the full 15-lane default set),
`POST /api/items` with a `description` string copy-pasted in the exact
Problem/Solution/Done-when/How-to-test/How-to-review Markdown shape this refinement skill
writes, `POST /api/v2/task/{id}/comment` for a realistic comment. Then Python Playwright
(`sync_playwright`, already installed, zero setup) logs in via the dev-bypass URL, clicks
the seeded card, and screenshots the fullscreen `TaskEditor` — both a full view and a tight
`clip=` crop of the description block for a legible close-up. The close-up crop made the
raw `**Problem:**` text and the cut-off `- [ ] Dragging an image file...` checklist item
unambiguous in a way the full-page shot alone was harder to read.

Work was done in a disposable `git worktree` off `origin/main` (not the shared base
checkout, which had another session's stray uncommitted files sitting in it), and fully
torn down afterward: `taskkill` the dev server (PID confirmed via
`Get-CimInstance Win32_Process` matching the worktree's own path, not just `netstat`'s
raw PID), `git worktree remove --force`, delete the throwaway branch and scratch DB/cookie
files. No code was committed — this was pure refinement/investigation, not implementation,
so no PR, no worktree-pool registration.

## Implications for Jengo

- For any vague-visual refinement ticket on a repo with a known dev-bypass/local-run
  recipe, treat "what would a REAL instance of this field's content look like" as the first
  design decision before writing any Playwright script — not an afterthought.
- This generalizes beyond TaskManager: any internal tool whose content is machine-generated
  in a known format (this refinement skill's Markdown descriptions, a templated email body,
  a generated report) should be screenshotted with THAT format as the seed, not a
  hand-typed placeholder sentence, when investigating a "looks bad" complaint about how
  that content displays.
- The finding fed directly into the refined ticket's Problem/Technical notes sections
  (`frontend/src/TaskEditor.tsx`'s Description field is a plain `<textarea>`, no markdown
  library exists in `package.json`) — verified via the same session's Playwright screenshot
  plus a `package.json` grep, not assumed.

## Connections to Existing Knowledge

- [[taskmanager-local-dev-bypass-auth-playwright-verification]] — the base recipe (dev
  bypass, port isolation, Playwright already installed) this reuses verbatim; this doc adds
  the "seed with realistic data" step that recipe doesn't cover.
- [[vague-visual-polish-feedback-vs-prior-hard-constraint-869egbvmb]] — same family
  (grounding subjective "doesn't look right" feedback via a real screenshot at real scale);
  that case was about visual weight/proportion of a fixed asset, this case is about content
  shape/format driving a rendering bug that only appears with realistic input.

## Actionable Takeaways

- When a refinement ticket is purely subjective ("looks bad/crap/ugly") with zero other
  detail, check first whether the repo has a documented local dev-bypass + Playwright
  recipe before defaulting to `needs input` — a live screenshot is often decisive.
- Seed screenshot fixtures with content matching the REAL production generator for that
  field (in JengoWork's case: this very refinement skill's Markdown format) — not
  arbitrary placeholder text — or the screenshot risks looking fine and missing the actual
  bug.
- Tear down every throwaway local-verification artifact (process, worktree, branch, scratch
  DB) before finishing a refinement-only session — nothing here produces a PR, so nothing
  should be left running or registered in the worktree pool.
