# TypeScript — non-obvious rules

- **A runtime schema (Zod, io-ts, etc.) should be the source of truth for its type**, via
  `z.infer<typeof schema>` — not a hand-written `interface` kept "in sync" with it manually.
  TypeScript cannot catch drift between a hand-written type and the actual runtime-validated
  shape; only deriving the type from the schema makes them structurally impossible to diverge.
- **`any` disables checking for that value AND everything it flows into** — one `any` at a
  boundary silently turns off type-checking for every downstream consumer, even ones that look
  fully typed. Prefer `unknown` at real boundaries (API responses, `JSON.parse`) and narrow
  explicitly before use.
- **Structural typing accepts accidentally-compatible shapes.** Two different string-based IDs
  (`UserId`, `OrderId`) are interchangeable to the compiler since they're both just `string` —
  swap the arguments and nothing complains. Use a branded/nominal type
  (`type UserId = string & { __brand: 'UserId' }`) wherever mixing up two same-shaped values
  would be a real bug.
- **The non-null assertion (`!`) doesn't check anything at runtime** — it only silences the
  compiler. If the value actually is null/undefined, the crash happens later, further from the
  real cause, and is harder to trace back to this line.
- **Optional chaining (`?.`) short-circuits the whole rest of the chain on the first
  null/undefined**, not just the immediate property — `a?.b.c.d` skips `b`, `c`, and `d`
  entirely if `a` is nullish, which can silently hide a bug in `c`/`d` that would otherwise throw.
- **Discriminated unions need a real literal discriminant field.** Exhaustiveness checking in a
  `switch`'s `default: const _: never = x` only works when TypeScript can narrow by a literal
  tag (`type: 'a' | 'b'`) — inferring the variant from which optional properties happen to be
  present does not narrow, and adding a new union member silently stops being caught by the
  exhaustiveness check.
- **`enum` has runtime footprint and reverse-mapping surprises** (numeric enums generate a
  reverse lookup object; some bundlers don't tree-shake them cleanly) — a `type` union of string
  literals plus `as const` is usually the safer default unless you specifically need the enum
  object at runtime.
