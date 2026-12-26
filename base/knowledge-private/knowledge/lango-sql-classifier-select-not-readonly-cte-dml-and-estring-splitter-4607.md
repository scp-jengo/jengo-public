---
title: Lango SQL classifier - "SELECT" is not read-only (functions, VALUES/TABLE, CTE bodies, data-modifying CTEs) and the E'...' splitter bypass found while refining it
source: JengoWork task 4607 (Lango board 64), backlog refinement session 2026-09-30; follow-up task 4672
type: pattern
date_integrated: 2026-09-30
tags: [lango, sql, classifier, fail-open, security, refinement, glob]
relevance_to_jengo: a scan-intake ticket names ONE instance of a construct class; probing the neighbouring constructs against the real code found three more holes the ticket never mentioned, one of them high severity in a different file
---

# Lango SQL classifier: "SELECT" is not read-only, and the quote scanner has an E'...' hole

## Core claims (all reproduced against develop b018564 with a throwaway console harness)

1. `SqlStatementClassifier.Classify` returns class `SELECT` for every one of: `SELECT set_config(...)`, `nextval`, `lo_import`, `pg_read_file`, `pg_terminate_backend`, `dblink`; the same calls behind `VALUES (...)`, inside a CTE body, under `EXPLAIN ANALYZE`, and as a `PREPARE p AS SELECT ...` body (PrepareBodyClass = SELECT, so `EXECUTE p` is decided as SELECT too).
2. `WITH d AS (DELETE FROM t RETURNING *) SELECT * FROM d` is classified SELECT. `ClassifyWith` skips each CTE body with `SkipBalancedParens` and only looks at the terminal keyword, so a real DELETE runs under a SELECT-only policy. Not in the ticket or the scan output. (`WITH d AS (DELETE ...) INSERT INTO archive SELECT * FROM d` is classified INSERT - the DELETE is invisible there too.)
3. The quote scanner only knows the doubled-quote (`''`) escape, not the backslash escape of PostgreSQL E'...' strings. A single unbalanced E-string is denied as ambiguous (fails closed), but a second E-string later in the batch re-balances the quote parity, so a further statement can hide inside what the scanner believes is a string. Filed as a separate high-priority follow-up task.
4. Policy matching is `Glob.IsMatch`: `*` matches any run of non-`/` characters. A new class named `SELECT FUNCTION` is therefore covered by a policy pattern `SELECT*`. Pick a class name that does not share a prefix with the broader class (precedent: `SELECT ... INTO` maps to `CREATE TABLE`, not to a SELECT-prefixed name).
5. One statement, one class. When a construct resolves to two restricted classes (function + `SELECT INTO`, DELETE-CTE + INSERT terminal) neither precedence order is safe - each lets a policy that denies the other class through. Deny as ambiguous instead.

## Technique worth reusing

Copy the self-contained classifier files (`SqlStatement.cs`, `SqlStatementClassifier.cs`, `SqlStatementParser.cs`) into a scratch console project outside the repo and print the class for a list of adjacent constructs. Two minutes, no repo build, no base-repo touch, and it turned a 4-line ticket into a verified spec plus two extra findings. Rule for any scan-intake ticket of the form "construct X is misclassified": enumerate X's siblings (other statement heads that reach the same class, other nesting positions, other spellings) and run them through the real code BEFORE writing Done-when.

Trap hit during the probe: a quoted Bash heredoc halves backslashes, so the first E-string probe silently tested `E'''` and reported "ambiguous - fails closed", a false reassurance. Write C# sources containing backslashes with the Write tool and read the echoed input back before trusting the result.

## Connections

- `lango-select-into-classifier-3150.md` - same family (leading keyword hides a later semantic change); this task is the function/CTE half.
- `lango-glob-single-star-backtracking-never-retries-double-star-4628.md`, `lango-glob-deny-sensitivity-role-based-matching-4617.md` - the glob semantics that make class naming a security decision.
- `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md` - the pre-seeded backlog handling this session followed (verify claims, set own intent_confidence, explicit status PUT).
- Siblings: 4608 (COPY classes, same file), 4600 (wire FunctionCall 'F' bypass), 4606 (prepared-statement re-execute). Fixing 4607 does not close those wire-level paths.

## Actionable

- When reviewing the implementation PR: probe mixed E-string and function-call inputs - the function scan must be E-string aware itself and must not reuse the flawed skipping helpers.
- The ADR 0033 sentence "a statement using a function this classifier does not recognise is denied (safe direction)" is false for function calls inside a SELECT; the 4607 spec requires correcting it. Note docs/adr has two files numbered 0033; the database-PEP one is the relevant file.
