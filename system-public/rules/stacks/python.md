# Python — non-obvious rules

- **Mutable default arguments are created once, at function-definition time, and shared across
  every call.** `def f(x=[]): x.append(1); return x` returns a growing list on every call
  because the same list object is reused — default to `None` and create the mutable value
  inside the function body.
- **Loop variables in closures are late-binding.** `[lambda: i for i in range(3)]` produces
  three lambdas that all return `2`, because they all look up the same `i` when finally called,
  not the value it held at creation time. Capture the value explicitly as a default argument
  (`lambda i=i: i`) if you need per-iteration binding.
- **`is` checks identity, not equality — don't rely on small-int/string caching.** CPython
  caches small integers and some string literals, so `is` can appear to "work" for small values
  in quick tests and then fail for larger numbers or different string sources. Use `==` for
  value comparison; reserve `is` for `None`/singleton checks.
- **A coroutine that's never `await`ed silently does nothing** — calling an `async def`
  function without `await`ing it just creates a coroutine object; the body never runs. Python
  only reports this as a `RuntimeWarning: coroutine was never awaited`, which is easy to miss in
  logs and doesn't fail the request.
- **Type hints aren't enforced at runtime.** A function annotated `def f(x: int)` will happily
  accept a string at runtime — hints are for static analysis (mypy/pyright) and IDEs only; use
  Pydantic/dataclass validation (or explicit `isinstance` checks) at any real boundary where bad
  input must actually be rejected.
- **A bare `except:` or broad `except Exception` hides real bugs, but doesn't catch everything
  you'd expect either.** `KeyboardInterrupt` and `SystemExit` inherit from `BaseException`, not
  `Exception`, so a bare `except Exception` won't accidentally swallow a deliberate shutdown —
  but it will swallow every genuine, unexpected bug in the block, which is usually the actual
  danger.
