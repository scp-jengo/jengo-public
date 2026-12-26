---
name: taskmanager-frontend-tsconfig-references-silent-noop
description: taskmanager/frontend's root tsconfig.json is references-only (files:[]) — bare `npx tsc --noEmit` silently checks nothing there too
metadata:
  type: project
---

Confirmed 2026-09-14 (task 3432 review, PR #103): `taskmanager/frontend/tsconfig.json` has
the same shape the review protocol's TSC-NOEMIT-ROOT-PROJECT-REFERENCES-SILENT-NOOP check
warns about (first documented on a client-platform) — `"files": []` plus
`"references": [{"path": "./tsconfig.app.json"}, {"path": "./tsconfig.node.json"}]`. A bare
`npx tsc --noEmit` from `frontend/` exits 0 with zero output regardless of real errors in
`src/`, because TypeScript only follows project references in `--build`/`-b` mode.

**Why:** this repo (TaskManager/JengoWork) is Jengo's own task tracker, reviewed
constantly by this same orchestration flow — an agent trusting a silent-noop `tsc` result
here would rubber-stamp real type errors in the exact tool used to review everything else.

**How to apply:** when independently verifying a taskmanager frontend PR, always run
`npx tsc -p tsconfig.app.json --noEmit` (confirmed real, catches actual errors), never bare
`npx tsc --noEmit`.

See [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] for the original a client-platform
finding this generalizes.
