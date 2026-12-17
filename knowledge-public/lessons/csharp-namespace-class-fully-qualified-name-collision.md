---
title: C# namespace and class with the same fully qualified name collide silently until a sibling type is added
type: pattern
tags: [csharp, dotnet, merge-conflicts, naming, build-error]
---

# C# namespace versus class name collision

## Core claim

A class and a namespace cannot share the same fully qualified name. If namespace `X.Y.Foo` exists and a class `Foo` is added in `X.Y` (by you, or by a sister PR merged in the meantime), the compiler resolves `Foo` as the class. `using X.Y.Foo;` then imports the members of a class (nothing useful) and every type previously visible through it disappears.

## Failure signature

- A cascade of `CS0246` (type or namespace not found) in files inside the conflicting namespace, even though the `using` looks right.
- `CS0118: 'Foo' is a namespace but is used like a type` in other files. Treat that line as the root cause.
- Sometimes `CS0104` (ambiguous reference) when both scopes are imported.
- The new class compiles fine in isolation, and `dotnet ef migrations add` surfaces it only as a build error.

When two PRs are merged and CS0118 plus CS0246 appear in different files, it is this pattern: mechanical, not semantic.

## Resolution

1. Rename the namespace, not the class (renaming the class changes API). Plural form is a cheap default (`Itinerary` to `Itineraries`).
2. Rename in every parallel layer (Models and Services) and update every `using` in the project and the test projects, which may have their own colliding sibling namespace.
3. Disambiguate shared simple type names with explicit qualification where both namespaces are imported.
4. Build and run tests locally before pushing, and do the rename in its own commit.

## Prevention

Before naming a new class `Foo` in namespace `X.Y`, grep for `namespace X.Y.Foo` and `using X.Y.Foo`.
