---
title: JwtSecurityTokenHandler.ValidateToken throws non-Security exceptions on malformed input
type: pattern
---

# JwtSecurityTokenHandler.ValidateToken throws non-Security exceptions on malformed input

`JwtSecurityTokenHandler.ValidateToken` does not only raise `SecurityTokenException` and subclasses. On malformed input (segments that are not valid base64url) it throws a plain `ArgumentException` (with a `FormatException` inner) before any signature or validity logic runs.

A wrapper that catches only `SecurityTokenException` therefore leaks an `ArgumentException` for inputs like `"not.a.token"`, turning every malformed Authorization header into a 500. That leaks information (500 vs 401 distinguishes malformed from expired), breaks rate-limit accounting, and floods operators with exception alerts on attacker-controlled input.

Fix: catch both `SecurityTokenException` and `ArgumentException` and return null. The contract of a validator is: well-formed and valid gives a principal, anything else gives null/false.

Tests that catch it: empty string, a string with no dots, `a.b.c` with non-base64url characters, random base64 bytes that decode but are not JSON. A "garbage in, null out" test is worth writing for any JWT wrapper. The same pre-validation behaviour exists in `JsonWebTokenHandler`; more generally, any parse-then-validate function may throw parse-class exceptions before reaching its validation contract.
