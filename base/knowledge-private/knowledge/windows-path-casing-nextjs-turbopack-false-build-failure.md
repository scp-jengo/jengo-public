---
name: windows-path-casing-nextjs-turbopack-false-build-failure
description: A Next.js/Turbopack (and webpack) build can fail deterministically with "Invariant: Expected workStore to be initialized" purely because the test/build command was invoked via a differently-cased path than the directory's real on-disk casing (Bash git-bash /c/temp/... vs the real C:\Temp\...) — not a real code defect
metadata:
  type: project
---

Confirmed on JengoWork task 3521 (jengo-components, EN+NL i18n starter scaffolding,
2026-09-17): verifying a scaffolded `nextjs-app` project with `./scaffold.ps1 -OutputPath
C:\temp\scaffold-test-3521` and then building it via the Bash tool (`cd
/c/temp/scaffold-test-3521/...`) failed **deterministically across 4 consecutive
attempts**, alternating between `Error occurred prerendering page "/_global-error"` and
`"/_not-found"`, both throwing `Error [InvariantError]: Invariant: Expected workStore to be
initialized. This is a bug in Next.js.` Both failing pages are Next.js's own auto-generated
framework-default pages — nothing the task's diff touched.

**Root cause:** the real on-disk directory is `C:\Temp` (capital T — confirmed via
`Get-ChildItem C:\ | Where Name -ieq 'temp'`), but the Bash tool's git-bash shell resolves
`/c/temp/...` using the literal lowercase spelling typed, not the OS's real casing. Windows
is case-insensitive but case-*preserving*, so both paths address the same physical files —
but Next.js's webpack/Turbopack build performs internal module-identity comparisons by
**string equality of the resolved absolute path**. When one internal resolution step returns
the OS's true casing (`C:\Temp\...`, e.g. via `fs.realpathSync`) and another uses whatever
casing the invoking shell passed through (`C:\temp\...`), the *same physical file*
(`next/dist/server/app-render/work-async-storage-instance.js`) gets instantiated as two
separate modules with two separate `AsyncLocalStorage` instances — so code checking "is the
work store initialized" against one instance sees `undefined` because it was actually set on
the other. This surfaced explicitly in a `--webpack` build's own warning output: *"Use equal
casing. Compare these module identifiers: ...C:\Temp\...work-async-storage-instance.js...
C:\temp\...work-async-storage-instance.js"* — the exact same file listed twice with
different casing.

**Fix / diagnostic:** re-run the identical build via the PowerShell tool using the path's
*real* casing end-to-end (`C:\Temp\...`, matching what `Get-Item`/`Get-ChildItem` reports) —
the build succeeds cleanly and deterministically on the first try, with the identical
source tree, identical `node_modules`, identical Next.js version. This is conclusive proof
the failure was a test-harness path artifact, not a code regression.

## Implications for Jengo

- **On this host, `/c/temp/...` (Bash) and `C:\temp\...` (PowerShell-typed-lowercase) are
  NOT safe to treat as interchangeable with `C:\Temp\...` for anything that runs a
  Next.js/webpack/Turbopack build** — always resolve and use the directory's *real* casing
  (check with `Get-ChildItem <parent> | Where Name -ieq <name>` if unsure) before invoking
  `npm run build`/`next build` against a path under it, especially a freshly-created scratch
  directory (`C:\temp`, `C:\tmp`) rather than an existing, already-consistently-cased project
  directory (`C:\projects\...`, where this has never surfaced).
- When a Next.js/Turbopack build fails specifically on framework-internal pages
  (`/_not-found`, `/_global-error`, `/_error`) with an `InvariantError` mentioning
  `workStore`/`requestStore`/similar internal Next.js AsyncLocalStorage state, and the
  failure is **non-deterministic about which page fails** across otherwise-identical
  reruns, suspect a duplicate-module-instantiation cause (path casing being the specific
  one confirmed here) before concluding the application code is broken — the task's own
  diff is very unlikely to be the cause if it never touches error/not-found pages or build
  config.
- This is a testing-methodology gotcha, not a jengo-components or scaffold.ps1 defect —
  `scaffold.ps1`'s own default `-OutputPath` (`E:\projects`) is a normal, consistently-cased
  project directory; the failure mode here was specific to choosing an ad hoc `C:\temp\...`
  scratch path for verification.

## Connections to Existing Knowledge

Related to [[shared-tmp-curl-output-race-on-orchestration-host]] (a different `/tmp`
vs `C:\tmp` hazard on this same host, for curl/API payloads rather than Next.js builds) —
both stem from this host's shared, ad hoc scratch-temp-directory conventions interacting
badly with a tool's own path-resolution assumptions. When verifying a scaffolded/generated
project on this host, prefer a task-ID-namespaced subdirectory under a path already known to
have consistent casing (or verify the casing explicitly first) rather than assuming any
`C:\temp\...`-style path is safe by default.
