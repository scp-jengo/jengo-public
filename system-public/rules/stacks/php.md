# PHP — non-obvious rules

- **`declare(strict_types=1)` at the top of every file.** Without it, PHP silently coerces
  argument types at call boundaries (a string `"5abc"` passed to an `int` param can become `5`
  with no warning) — behavior that can differ between environments depending on `php.ini`.
  Strict types make a type mismatch a hard `TypeError` instead of a silent coercion.
- **Prefer typed DTOs/value objects over raw associative arrays for anything crossing a
  boundary** (API payloads, service method returns). A typo'd array key (`$data['emial']`)
  fails silently by returning `null` — a typed property with the wrong name fails to compile or
  throws immediately.
- **Use `===`/`!==`, not `==`/`!=`, unless you deliberately want type juggling.** PHP's loose
  comparison has well-known surprises with numeric strings and mixed types; strict comparison
  removes an entire class of "why did this if branch run" bugs.
- **Arrays are copy-on-write value types; objects are always passed by handle.** Passing an
  array into a function and mutating it inside does not affect the caller's copy; passing an
  object and mutating its properties does. Mixing up which one you're holding is a common
  source of "my changes didn't take effect" (or the opposite) bugs.
- **The null coalescing operator (`??`) only catches `null`/undefined, not falsy values.**
  `$x = $data['count'] ?? 10;` leaves `$x` as `0` when `$data['count']` is legitimately `0` —
  don't reach for `??` when you actually mean "falsy" or "empty".
- **PSR-4 autoloading requires the namespace to match the directory structure exactly.** A
  mismatch doesn't fail at `composer install` — it only surfaces as a runtime
  "Class not found" fatal the first time that specific class is autoloaded, which can be far
  from the actual typo.
