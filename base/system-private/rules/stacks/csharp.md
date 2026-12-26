# C# / .NET — non-obvious rules

- **Propagate `CancellationToken` all the way down.** Accepting `ct` in a controller action
  or top-level method and then calling inner `async` methods without forwarding it means the
  token does nothing — a client disconnect or request timeout can't actually stop the work
  underneath. Every `async` method in the chain needs its own `CancellationToken` parameter
  passed through to `SaveChangesAsync`, `HttpClient` calls, `Task.Delay`, etc.
- **`async void` swallows exceptions.** Outside of a UI event handler, an `async void` method's
  exception cannot be caught by the caller — it crashes the process (or vanishes) instead of
  propagating. Always use `async Task`, even when nothing awaits the result.
- **Captive dependency:** injecting a Scoped or Transient service directly into a Singleton
  freezes it at the Singleton's lifetime (first resolution) instead of per-request/per-scope
  behavior — a DbContext resolved this way silently reuses one connection/tracking cache
  forever. Resolve scoped services inside a Singleton via `IServiceScopeFactory.CreateScope()`.
- **`DateTime.Now` vs `DateTime.UtcNow`:** anything persisted, compared across machines, or sent
  over an API must use `UtcNow` — `Now` depends on the server's local timezone/DST and breaks
  the moment the host's timezone differs from what was assumed during development.
- **EF Core read-only queries need `.AsNoTracking()`.** Without it, every entity loaded is
  attached to the context's change tracker; loading the same row from two different queries in
  one request can throw a duplicate-tracking exception, and read-heavy endpoints pay tracking
  overhead for data that's never mutated.
- **String identifier comparisons need an explicit `StringComparison`.** The parameterless
  `string.Equals`/`==` uses culture-aware comparison, which can differ by server locale (e.g. a
  Turkish-locale host lowercasing "I" differently) — use `StringComparison.Ordinal` for IDs,
  keys, and anything not meant for human display.
- **`record` value equality breaks silently with mutable reference-type members.** A `record`
  with a `List<T>` property compares that property by reference, not contents, so two records
  holding "equal" lists still compare unequal — records are only safe as value types when every
  member is itself immutable/value-equal.
