---
title: NuGet NU1605 on an untouched project: check for a stale explicit low pin before assuming a real conflict
type: pattern
---

# NuGet NU1605 on an untouched project: check for a stale explicit low pin before assuming a real conflict

`dotnet restore` can fail with `NU1605: Detected package downgrade` on a project nobody touched, months after it last built. NuGet uses nearest-wins for a project's direct `PackageReference`s, so an old explicit pin that used to be at or above the transitive floor becomes a downgrade once transitive dependencies drift to a higher minimum.

Diagnose with `dotnet nuget why <project.csproj> <Package>`. If several independent paths (cloud SDKs, telemetry, logging/hosting) all resolve to the same higher version and only your own explicit pin pulls it down, the pin is stale rather than protecting against a real incompatibility.

Fix: usually remove the stale explicit pin rather than bump it (it would go stale again). Re-add a pin only for a real reason (a known-bad release, an API removed in the newer version).

Caveat: a clean restore only means restore works. Re-run a full build and the tests, since unrelated compile or runtime regressions can hide behind a restore failure. Check whether the project is even in your diff before debugging it as your own change.
