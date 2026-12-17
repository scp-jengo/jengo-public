---
title: node --test hangs after finishing when the required module has a top-level setInterval
type: pattern
---

# node --test hangs after finishing when the required module has a top-level setInterval

`node --test file.test.js` does not force-exit. If a required module leaves an open handle on the event loop (a module-scope `setInterval`, an open listening socket), the run prints all results and then the process hangs. It is easy to misdiagnose as a stuck test when every test has already finished: if the summary with pass/fail counts is printed before the hang, it is this issue.

Fixes:
1. Node 22+: `--test-force-exit` forces exit once the run is done. Put it in the project's `test` npm script as part of the same change that adds the first test file, so CI and future sessions do not hit the hang.
2. Structural, usually better for single-file servers: gate the listener with `if (require.main === module) { server.listen(...) }` and add `module.exports = { ...internals }`. Production behaviour (`node server.js`) is unchanged, and the file becomes requireable for deterministic unit tests of internal logic without a real listener or a live API key.
