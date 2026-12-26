---
title: SQL leading-keyword classifiers miss statement forms where a LATER keyword changes write/read nature (SELECT INTO)
source: JengoWork task 3150 (Lango board 64), PR #9, review session 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [code-review, fail-open, sql, classifier, lango, security]
relevance_to_jengo: extends the growing fail-open-classifier finding family this review protocol already tracks (SSH command parsing, WAF/SEO checkers, etc.) with a new confirmed concrete instance in a brand-new domain — database statement classification
---

# SQL leading-keyword classifiers miss statement forms where a LATER keyword changes write/read nature

## Core Claims

1. A SQL statement classifier that decides class purely from the LEADING keyword (`SELECT`/`INSERT`/`DROP`/…) can be confidently wrong, not just ambiguous, when a later keyword in the SAME statement changes what the statement actually does.
2. PostgreSQL's `SELECT ... INTO new_table FROM ...` form is the concrete instance: it is syntactically a `SELECT` (same leading keyword, same shape a naive classifier expects) but semantically a `CREATE TABLE AS` — it creates a new persistent table and populates it with the query's result. A policy engine that authorizes by leading-keyword class alone (`Allow: SELECT`, `Deny: CREATE TABLE`) silently permits table creation + full data duplication under a "read-only" grant.
3. This is a genuinely different failure mode from the "ambiguous construct" case the classifier's own design already defends against (unterminated quotes, unrecognised leading keyword, etc.) — those fail safe (deny). `SELECT INTO` fails UNSAFE (confidently allow) because the classifier never looks past the leading keyword at all for the `SELECT`/`TABLE`/`VALUES` branch.
4. The same gap exists at every call site that resolves a statement's class from its leading keyword only — in this codebase, both `SqlStatementClassifier.Classify`'s direct switch AND `ClassifyWith`'s CTE-terminal-statement switch (`WITH x AS (...) SELECT * INTO t FROM x` has the identical hole).

## Key Concepts

- **Leading-keyword classification**: deciding a statement's policy-relevant class from only its first token. Cheap and usually correct, but blind to any construct where a keyword LATER in the statement changes semantics without changing the leading token.
- **Fail-open vs. fail-closed classification gap**: a classifier that returns `IsAmbiguous=true` on a construct it doesn't understand fails SAFE (the task's own architecture, ADR 0018/0031, explicitly designs for this). A classifier that returns a CONFIDENT but WRONG class fails UNSAFE — worse, because nothing downstream knows to treat it with suspicion.

## Key Relations

- Fail-open classification gaps recur across every "decide an action's class from parsed text" component this review protocol has audited (SSH command parsing, WAF/SEO auditors, referrer classifiers keyed on domain-only matches that ignore path — see `referrer-classifier-path-qualified-domain-entry-host-only-match-551.md`). `SELECT INTO` is the SQL-PEP instance of the same general shape: a construct whose true behavior lives PAST the point the classifier stops reading.
- The fix pattern is the same across all these: scan for the specific keyword/qualifier that changes meaning (here: a top-level `INTO` between the select-list and `FROM`) BEFORE returning the naive/leading classification, using the same quote/paren tracking machinery the classifier already has for everything else.

## Architecture / Mechanism

In `Lango.Proxy.Database/SqlStatementClassifier.cs` (PR #9, Lango repo):
```csharp
"SELECT" or "TABLE" or "VALUES" => Simple(statementText, "SELECT"),
```
This line (and the structurally identical `ClassifyWith` terminal-statement switch) never scans the rest of the statement for `INTO`. Confirmed live with a throwaway xUnit test on the PR branch:
```
SqlStatementParser.Parse("SELECT * INTO copy_of_secrets FROM secrets").Statements[0].StatementClass
=> "SELECT"   (should be something else — this creates and populates a table)
```
Build was clean, 928/928 existing tests passed — none of them exercised `SELECT INTO` at all, because nothing suggested it was a distinct case to test.

## Implications for Jengo

When reviewing ANY new statement/command/URL classifier whose job is to gate policy on a parsed action (SQL, shell, HTTP, referrer domains, file paths), the review checklist's existing habit of checking "does an unrecognised construct fail closed" is necessary but NOT sufficient. Also ask, explicitly: **"is there a real-world construct in this language that shares a leading token/keyword with a SAFE class but has DIFFERENT actual behavior because of something later in the statement?"** For SQL specifically, always check `SELECT INTO` by name — it is the single most common instance of this shape in PostgreSQL/T-SQL. Do not rely on "the test suite is huge and passes" as reassurance; a 928/928-passing suite proved nothing here because no test author had reason to think of this specific construct.

## Connections to Existing Knowledge

- `referrer-classifier-path-qualified-domain-entry-host-only-match-551.md` — same shape: a classifier reads less of the string than the policy-relevant distinction requires.
- The giant embedded review-protocol prompt already carries ~70 named "CHECK" patterns for this class of bug across many codebases; this is a new, concrete, Lango-specific instance worth citing the next time a database/SQL PEP (or any new statement-classifying PEP) is reviewed on this board.

## Actionable Takeaways

- On any future Lango database-PEP review (PostgreSQL or a future MySQL/MSSQL PEP), explicitly test `SELECT INTO` (or the dialect's equivalent side-effecting read syntax) before approving.
- When reviewing a leading-keyword-only classifier in ANY language, spend one deliberate pass asking "what construct in this language shares this leading token but does something else."
