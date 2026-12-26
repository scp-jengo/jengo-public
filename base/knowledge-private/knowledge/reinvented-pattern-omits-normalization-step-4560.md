---
name: reinvented-pattern-omits-normalization-step-4560
description: when a task says "reuse pattern X, don't reinvent it", verify by diffing the new code against X line-by-line - a similar-looking reimplementation can drop exactly the normalization step that matters for realistic input
metadata:
  type: project
---

Confirmed live (task 4560, jengo-desktop PR #44 → follow-up PR #46): the task's own "How to
review" instruction was explicit — "Confirm the fix reuses the same trailing-separator
normalization pattern as `PolicyEngine.FindWorkspace` rather than reinventing it." The
shipped fix looked structurally similar (append `Path.DirectorySeparatorChar`, then
`StartsWith`) but omitted one line `PolicyEngine.FindWorkspace` has:
`TrimEnd(Path.DirectorySeparatorChar)` on the configured path BEFORE appending a fresh
separator. Without that trim, a configured folder path that already ends with a backslash
(`C:\Users\<user>\Docs\` — a completely ordinary way to paste a path from Explorer's address
bar, and nothing in this app's settings UI trims or validates it) produces a doubled
separator (`...Docs\\`) that no real file path can ever match, silently 404ing every
legitimate file inside that folder forever. Confirmed with a real `dotnet run` throwaway
console app comparing both normalization functions against the same input: the new fix
returned `false` (bug) where `PolicyEngine.FindWorkspace`'s exact pattern returned `true`
(correct) for the identical trailing-backslash-configured folder + legitimate subpath.

**Why:** "Reuse pattern X" is a stronger instruction than "do something similar to X" — it
means the new code's edge-case behavior should be IDENTICAL to X's, not just its general
shape. A reviewer (or the implementing session itself) who confirms "yes, it appends a
separator before StartsWith, same idea as X" without diffing line-by-line against X's actual
implementation can miss that X handles an edge case (a pre-normalized input) the new code
doesn't. This is easy to miss because the new code passes every OBVIOUS test case (a normal
folder path with no trailing separator, which is what a developer typically types while
testing) — the gap only shows up for a specific, unglamorous input shape a developer
wouldn't naturally think to type into curl by hand.

**How to apply:** Whenever a task instructs "reuse the pattern from file:line X" for a
normalization/validation/sanitization routine, do not accept "structurally similar" as
proof of compliance. Read the referenced implementation's FULL body (every line, not just
the headline operation it's cited for) and diff it against the new code step by step — any
line present in the reference but absent in the new code is a candidate gap. For path/string
normalization specifically, always test the "already normalized" input shape (a path that
already ends with the separator you're about to append, a string that's already trimmed,
etc.) in addition to the "needs normalization" shape the bug report itself used as its
example — the reference implementation's extra step usually exists precisely to handle that
case safely. Verify live with a real throwaway console app running the actual .NET
functions (or equivalent for other languages) side by side on the same input, rather than
reasoning about string operations by inspection alone — `Path.GetFullPath`'s trailing-
separator-preservation behavior is well-defined but easy to get wrong from memory. See also
[[mask-then-blind-repost-corrupts-secret-on-save-4559]] and
[[powershell-file-mode-argument-injection-is-corruption-not-rce-4561]] for the sibling
findings in this same bundled security PR — all three tasks in the batch had at least one
Done-when bullet the merged PR satisfied only partially, none caught by the PR's own
(in this case nonexistent) test suite.
