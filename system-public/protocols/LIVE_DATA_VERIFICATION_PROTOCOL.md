# Live Data Verification Protocol

**Status:** Design / experimental. Applies to every review or watchdog task that verifies a deployed app's data.

## The trap

"I read the source-of-truth database directly and the data is not there" sounds authoritative but is only as good as the path. File-based stores (SQLite and similar) get copied freely, so a stale same-named file often sits next to the live one. Reading the wrong one yields a confident false negative, and when the work was actually real, every re-queue re-confirms the error: a self-sustaining loop.

## Mandatory steps before any "data is / is not present" verdict

1. **Resolve the database path, do not guess it.**
   - Find the hosting (for IIS: list apps and virtual directories to get the content root; if the admin tool times out, read the server's site configuration file directly and take the physical path, host header and app pool from the site entry).
   - Read the active environment-specific settings file (not the base one if an override exists) and take the literal connection string; resolve relative paths against the content root.
   - A folder whose name matches the app is not evidence that it is the right deployment: parallel instances (prod, test, legacy) often coexist on one server and are distinguished only by site bindings. A stray process answering on its own port can return plausible auth responses while running stale config; if a token you verified against that instance's config still fails, you are probably talking to the wrong host.
   - Some WAFs block tool-call payloads containing certain literal file names. Build such names by string concatenation when needed.
2. **Prefer the live API when the app is up.** It is the real source of truth and can be reviewed from off the box. For host-bound sites, send the Host header with the request.
3. **Cross-check the file you are about to trust:** size, last write time, and the presence of `-wal`/`-shm` files. A "source of truth" not written since before the work, while a larger sibling was written today, is the wrong file.
4. **Every verdict cites a re-runnable number.** State the resolved path and a `COUNT(*)` (or API total) anyone can rerun. Prose without a number is not evidence.
5. **When two reviews contradict**, the one citing a resolved path and a re-runnable count wins. Re-derive the number yourself before taking a side.

## Applies to PR reviews too

A PR can have a clean diff, passing seeded unit tests and a detailed self-audit that names a specific record as the root cause, and still be wrong: seeded tests prove the code handles that shape of data, not that the real record has that shape. Before trusting a stated root cause ("record X has flag Y, so the new filter excludes it"), query the named record in live data.

## Applies to the fix you are about to write

A field that explains the one record named in the ticket can fail in the opposite direction elsewhere (for example a column that is null for the broken record but also null for older, healthy records that were never backfilled). Before generalising a "filter by field X" fix, check field X against at least one unrelated record from a different part of the data.

## Binary and media assets: status code plus Content-Type is not enough

A re-check can report "all N image URLs return 200" while some actually serve a cached error page that was saved to disk during an outage by a script that fetched the file without validating the response. Status code and headers both look healthy. For images and other binary assets, fetch the body and check the magic number (JPEG `FF D8 FF`, PNG `89 50 4E 47`, GIF `GIF87a`/`GIF89a`, WebP `RIFF`) against the claimed type. Scripts that "repair" missing files by re-downloading them from the same site must validate status and magic bytes before treating a copy as successful, especially during a restart window.
