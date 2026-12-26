---
title: A bulk "N files fail the same check" sweep can silently mix unrelated root causes
source: JengoWork task 757 (jengo-system-private, fix-broken-param-blocks.ps1)
type: pattern
date_integrated: 2026-08-26
tags: [powershell, root-cause-analysis, tooling, jengo-system-private]
relevance_to_jengo: task 757's own investigation (from task 724) found 45 tools/*.ps1 files all failing [scriptblock]::Create and assumed all 45 shared one cause (an AUTO-USAGE TRACKING injection landing inside a param() block). Only 15 actually did.
---

# Bulk "N files fail the same check" sweep can silently mix unrelated root causes

## Core Claims
1. A sweep that groups files by a shared SYMPTOM (here: "fails to parse") does not prove a shared CAUSE - it only proves the symptom is shared.
2. Before writing a fix for "all N files," get each file's actual parser/compiler error, not just a boolean pass/fail, and cluster by error signature.
3. Removing injected boilerplate by matching its own literal text (rather than enumerating every possible surrounding shape) is a robust way to undo a mechanical injection wherever it landed.

## Key Concepts
- **Symptom-clustering vs cause-clustering**: grouping "45 files fail [scriptblock]::Create" is symptom-clustering. Actually calling `[System.Management.Automation.Language.Parser]::ParseInput` and reading `$errors[0].Message`/`StartLineNumber` per file is cause-clustering.
- **Literal-text injection removal**: when a script injects an identical block of text into many files (here, a 3-line AUTO-USAGE TRACKING block), matching that block by its own escaped literal text - not by the syntax construct it happens to have landed inside ([Parameter(...)] attribute vs bare parameter vs mid-attribute-list) - lets one pattern remove it regardless of position. Verify the removal actually restores valid syntax before writing (parse-verify gate), since a file can have an unrelated second bug that makes verification fail even after correct removal.

## Architecture / Mechanism
Task 757's investigation (from task 724) ran `[scriptblock]::Create` against 263 files containing an "AUTO-USAGE TRACKING" marker, found 45 that threw, and wrote the task assuming all 45 shared the fix-broken-param-blocks.ps1 regex gap. Actually diagnosing each file's PowerShell parser error split the 45 into 4 groups:
- 15 files: AUTO-USAGE TRACKING landed inside an unclosed param() block (any position) - the described bug, fixed by task 757.
- 10 files: mojibake-corrupted emoji bytes (double UTF-8 encoding) breaking a `Write-Host "..."` string literal mid-string - unrelated pre-existing corruption.
- 11 files: `"$Variable: text"` inside a double-quoted string, parsed by PowerShell as a `$Variable:` drive-qualifier instead of a variable reference (needs `${Variable}:`) - unrelated pre-existing bug.
- 9 files (incl. create-ai-prompting-tasks.ps1 which has both this and the param-block bug): misc - backslash-escaped quotes inside a PS double-quoted string (backslash is not an escape char there; PowerShell terminates the string early), unescaped `'` inside a single-quoted string (needs doubling `''`, not backslash), a markdown backtick before "u" read as the start of a `` `u{...} `` Unicode escape.

## Implications for Jengo
- When a task description says "N files/things are broken the same way" based on a prior sweep, re-verify the actual error for a sample (or all, if cheap) before writing a fix scoped to "all N" - the sweep's own premise can be wrong.
- When it is wrong, don't silently expand the fix to cover unrelated bug classes in the same PR/commit - that muddies review and mixes unrelated risk. File a separate follow-up task per the DEFERRED-SCOPE FOLLOW-UP rule, with the root-cause breakdown already done so the follow-up doesn't have to re-diagnose.
- For future "remove an injected boilerplate block" fixes: match by the block's own literal text + a parse-verify gate, not by trying to enumerate every syntactic shape the injection could have landed in.

## Connections to Existing Knowledge
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] - same family of "don't trust an inherited claim, verify directly" discipline, applied here to a bug-cause claim instead of a wiring claim.

## Actionable Takeaways
- For any "fix all N files matching symptom X" task, run the real diagnostic (parser, compiler, linter - whatever produces the symptom) once per file and cluster by message before assuming one fix covers all of them.
- fix-broken-param-blocks.ps1 (jengo-system-private/tools/) now demonstrates the literal-text-match + parse-verify-gate pattern; reuse it as a template for similar "undo a mechanical injection" fixes.
