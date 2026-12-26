# CSV export cell-serializer: verify money-field ORM type before trusting object-branch handling

When reviewing a CSV export/streaming feature whose cell-serialization helper is shaped like:

```ts
function csvCell(value: unknown): string {
  if (value == null) return "";
  const s = typeof value === "object" ? JSON.stringify(value) : String(value);
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
```

this looks correct for every primitive field, but the `typeof value === "object"` branch is a
latent trap for money/decimal columns specifically. Many ORMs (Prisma's `Decimal` type backed by
`decimal.js`, TypeORM's `decimal` columns, etc.) return money fields as **objects** with a
`toJSON()` that returns a numeric *string* (e.g. `"123.45"`). `JSON.stringify(decimalValue)` then
produces the JSON-encoded string `"123.45"` (i.e. the literal characters `"123.45"`, quotes
included) — and that string itself contains `"` characters, so the CSV quoting regex fires a
*second* time, wrapping it again and escaping the inner quotes: the cell renders as `"""123.45"""`
in the file instead of a plain number. This directly violates the common acceptance criterion
"amounts should open as numbers in Excel/Sheets, not text."

**Detect by:** before trusting this cell-serializer as correct, find the ORM schema definition for
every money/amount field the export touches and confirm its column type. If it's `Decimal`, this is
a live, in-scope bug — flag CHANGES REQUESTED with a one-line fix (special-case
`typeof value === "object" && "toString" in value` to emit `value.toString()` rather than
`JSON.stringify`, or normalize to `Number(value)` before it reaches `csvCell`). If it's a plain
numeric type (`Int`/`Float`/`Decimal(precision)` mapped to a JS `number`), the branch is dead for
that field and the export is correct as written.

**Why a mocked-Prisma test suite can't catch this either way:** a test harness that mocks the ORM
client (`vi.fn(async () => [...])` returning plain JS object literals with `amount: 54`) never
exercises the real driver's runtime type — the mock always hands back a plain `number`, regardless
of what the real column type is. A green "6/6 tests pass" on the export's own test file is not
evidence either way; only reading the schema (or hitting a real, seeded database) resolves it.

## Confirmed instance (task 1666, PR #12, a client-ride)

Reviewed `exportService.ts`'s `csvCell` with exactly this shape. `finalFare`, `commissionAmount`,
`driverEarnings`, `amount`, `amountDue`, `mpesaAmount` all looked like plausible `Decimal`
candidates for a ride-hailing app's money fields. Checked `schema.prisma` directly: every one of
them is declared `Int` (KES stored as whole-shilling integers), so Prisma Client returns plain JS
numbers and the object branch never fires for these fields — no bug. Also independently confirmed
live: booted the real API against 2000 seeded rides and curled all three export endpoints; every
money column round-tripped as an unquoted plain number, `commissionRate: 0.15` too (a `Float`,
same non-object path). The check itself is what's reusable, not the specific finding — the same
export shape in a codebase that DOES use `Decimal` for money would ship this bug straight past a
build-clean, tests-green review.

## Reuse

Add "check the ORM's declared type for every field a `typeof value === "object"` serializer branch
might receive" to the review checklist wherever a CSV/export cell-formatter uses `JSON.stringify`
as its generic object fallback — this generalizes beyond Prisma/`Decimal` to any ORM/driver whose
numeric wrapper type serializes via `toJSON()` returning a string (arbitrary-precision decimal
libraries almost universally do this to avoid float-precision loss, so it recurs constantly in
fintech/billing/commission-adjacent export features).
