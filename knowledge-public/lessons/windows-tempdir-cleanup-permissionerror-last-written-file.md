---
title: Windows: TemporaryDirectory cleanup fails on the last file a test wrote
type: pattern
tags: [windows, python, tempfile, testing]
---

# Windows: tempfile.TemporaryDirectory() cleanup fails on the last file written

## Symptom

A Python test writes several small files quickly (for example saving PNG chunks in a loop) inside `with tempfile.TemporaryDirectory() as tmp:`. On exit, cleanup deterministically raises:

```
PermissionError: [WinError 32] The process cannot access the file because it is being used by another process
```

It is always the last file written, milliseconds before cleanup. Every write used its own `with open(...)` block and closed properly.

## Root cause

Not an application bug. It is consistent with real-time antivirus protection or search indexing holding a transient scan lock on the freshest file in a burst of writes. A lingering image handle was ruled out because the failing file was only ever written, never read.

## Fix

```python
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    ...
```

Available since Python 3.10 and designed for this. Before applying it, check that every write already uses a context manager (no real handle leak). If so, this is the Windows scan-lock race, not a new bug.
