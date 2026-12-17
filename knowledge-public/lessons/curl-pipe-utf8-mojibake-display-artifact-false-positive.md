---
title: A mangled non-ASCII character seen through a shell pipe may be a display artifact, verify raw bytes first
type: pattern
tags: [verification, curl, utf-8, mojibake, review]
---

# curl piped into a JSON pretty-printer can mangle UTF-8 for display only

## Core claims

1. On a Windows host using a git-bash/MSYS shell, piping `curl` output into `python -m json.tool` can show non-ASCII text as mojibake (UTF-8 bytes read as Windows-1252) purely as a display artifact. The bytes on the wire are correct. An arrow (U+2192) appeared as three escape codes instead of one.
2. It is the read-side sibling of the known write-side problem (inline `curl -d` with non-ASCII arguments getting mangled).

## Ground-truth check

Save the response to a file (`curl -o file`), read it in binary mode in Python and hex-dump the suspect slice. If the bytes are the correct UTF-8 encoding, the corruption is in the local pipe, not the server. A real browser rendering the same string correctly is supporting evidence.

## Rule

Never file a "changes requested" or correctness claim off a garbled-looking character seen through a shell pipe without first confirming at the byte level. A real server-side mojibake bug looks different: it persists when you re-fetch the value.
