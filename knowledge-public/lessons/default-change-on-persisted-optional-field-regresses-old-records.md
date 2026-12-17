---
title: Changing the default of an optional persisted field silently changes every existing record that predates the field
type: pattern
tags: [schema, defaults, json, persistence, testing, migration]
---

# A default change affects old records that lack the field

## Case

A ticket "default new tenants to English instead of Dutch" looked like a two-line change: flip a record's default value and a response-mapping fallback. Both compiled, unit tests passed, and the ticket's own checklist was satisfied. A check against committed fixtures found a regression: some persisted config files had no language key at all (they predate the field). JSON record deserialization fills a missing key from the current compiled default at read time, so after the flip every already-configured tenant lacking the key silently started reporting the new language, with nothing rewritten on disk.

Unit tests built from `new Record()` cannot see this: the constructor default and the deserializer's fallback come from the same source, so the test only exercises the "no file" branch.

A second bug surfaced in the same check: a response fallback was a flat literal independent of a sibling field, producing a self-contradictory pair (explicit language one value, language list another). Derive the fallback from the sibling field instead of hardcoding it.

## Rules

- When changing the default of an optional persisted field, test both "brand-new record gets the new default" and "an old record that never had the field keeps the old behavior". Pin the old default for the missing-key case at the read choke point.
- Build the regression test from raw JSON (or a row) that lacks the key. Committed fixtures are often the cheapest proof the problem is real.

## Side lesson

On a case-insensitive filesystem, a recursive delete of a lowercase `data` path also matched and removed a real source folder named `Data`. Never recursively delete a path guessed by name; list the directory first and run `git status` immediately afterwards.
