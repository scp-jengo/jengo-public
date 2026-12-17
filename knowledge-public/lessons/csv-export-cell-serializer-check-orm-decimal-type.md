---
title: CSV export cell serializer: verify the ORM type of money fields before trusting the object branch
type: pattern
tags: [review, csv, orm, decimal, testing]
---

# CSV cell serializer and decimal money fields

A cell helper shaped like this looks correct for primitives:

```ts
function csvCell(value: unknown): string {
  if (value == null) return "";
  const s = typeof value === "object" ? JSON.stringify(value) : String(value);
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
```

But many ORMs (Prisma `Decimal` via decimal.js, TypeORM decimal columns) return money as objects whose `toJSON()` yields a numeric string. `JSON.stringify` then produces `"123.45"` including quotes, the quote-escaping regex fires a second time, and the cell becomes `"""123.45"""` instead of a number. That violates the usual criterion that amounts open as numbers in Excel or Sheets.

## Detect

Find the schema definition of every money field the export touches. If it is a decimal type, flag it (fix: emit `value.toString()` or normalise with `Number(value)` before the helper). If it maps to a plain JS number (integer or float), the branch is dead and the export is correct.

## Why mocked tests do not catch it

Tests that mock the ORM client return plain number literals, so a green suite is no evidence either way. Only the schema or a real seeded database resolves it. In one review, every money column turned out to be an integer type and the export was fine, but the check is what is reusable.
