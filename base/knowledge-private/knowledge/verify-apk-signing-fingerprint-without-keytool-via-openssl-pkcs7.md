---
title: Verify an APK's signing-certificate fingerprint against assetlinks.json without keytool/Java
source: task 869ejmh24 (a client Insights TWA Android app), PR #1089, 2026-08-17
type: tool
date_integrated: 2026-08-17
tags: [android, twa, apk, code-signing, review-verification, openssl, digital-asset-links]
relevance_to_jengo: orchestration hosts commonly lack a JDK/Android SDK; this is the review protocol's
  own explicitly-requested check ("keytool -list -v") done with tools that are actually present
---

# Verify an APK's signing-certificate fingerprint without keytool/Java

## Core Claims
1. A review task can explicitly ask to "run `keytool -list -v` on the keystore" when neither the
   keystore file nor a JDK is reachable from the reviewing host — the *intent* (does the declared
   SHA256 fingerprint in `assetlinks.json` match the key that actually signed the APK) can still be
   verified directly from the deployed APK, without ever touching the keystore.
2. Verifying against the deployed APK's own signature is strictly stronger than verifying against a
   keystore file: it confirms the fingerprint matches what was *actually shipped*, not just what a
   keystore *claims* to be capable of producing.
3. `openssl`, `unzip`, and Python's stdlib are enough — no Java, no Android SDK, no `apksigner`.

## Mechanism
Most Bubblewrap/`apksigner`-built APKs are still signed with the legacy v1 (JAR) scheme in addition
to v2/v3, which stores the signer certificate as a PKCS#7 blob at `META-INF/<KEYALIAS>.RSA` (or
`.DSA`/`.EC`). That blob is directly readable by `openssl pkcs7`:

```bash
curl -s -o app.apk https://example.com/app.apk
unzip -o -j app.apk META-INF/<ALIAS>.RSA -d .      # find the alias via: unzip -l app.apk | grep META-INF
openssl pkcs7 -inform DER -in <ALIAS>.RSA -print_certs -out cert.pem
openssl x509 -in cert.pem -noout -fingerprint -sha256
```

Compare the output directly against `sha256_cert_fingerprints` in `assetlinks.json` — same colon-hex
format `keytool -list -v` would print.

Package name and target host can be cross-checked the same way, without `aapt`/`apktool`:
- `AndroidManifest.xml` (binary AXML) — package name and component names are stored as UTF-16LE
  strings in the string pool; `data.decode('utf-16-le', errors='ignore')` + a printable-ASCII regex
  surfaces them directly.
- `resources.arsc` — Trusted Web Activity apps (via `androidbrowserhelper`) store the launch URL,
  hostname, and Digital Asset Links `asset_statements` JSON as plain resource-table strings. These
  are frequently stored as *raw UTF-8*, not UTF-16 — a plain `grep -a` / raw-bytes search catches
  them when the UTF-16LE decode misses them. A hit like
  `{"namespace": "web", "site": "https://app.example.com"}` next to `bubblewrap-cli` in the same
  string-pool region also confirms the app was actually built with Bubblewrap, not hand-rolled.

## Implications for Jengo
- The review protocol's own "How to review" text can reference a specific tool (`keytool`) that
  simply isn't present on the orchestration host. Don't treat that as a verification dead-end or an
  excuse to skip the check (or worse, trust the PR's claimed fingerprint unverified) — re-derive the
  same fact through whatever's actually on hand. `openssl` + `unzip` are present on this host by
  default; they suffice for this entire class of Android code-signing check.
- When a task's checklist references an artifact ("the deployed APK", "the keystore") that isn't in
  the PR diff, check whether it's already live before assuming it isn't. In this task, a concurrent
  session finished building/signing/uploading the APK to the target URL *during* this review session
  (uploaded ~5 minutes into the review) — the first `curl` against it returned a stale SPA-fallback
  200, and a second `curl` minutes later returned the real 958KB APK. Re-check artifacts that are
  plausibly still being produced by a concurrent session rather than concluding a checklist item is
  unimplemented from one stale read.
- False-positive trap: a `find … -iname "*.jks"` sweep of a shared orchestration host can surface
  unrelated directories/files that merely *look* like a keystore by name coincidence (confirmed: an
  empty leftover npm temp dir literally named `<random>.jks`, and a `vault_keystore.txt` that turned
  out to just be this same session's own earlier `vault search keystore` command output redirected
  to a temp file). Always open/`file`-check a found candidate before treating it as the real
  artifact — don't stop at the filename match.

## Connections to Existing Knowledge
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — same shape of lesson: a
  missing expected tool (browser MCP / keytool) doesn't mean the underlying verification is
  impossible, only that the literal command named in the instructions needs a substitute.
- [[shared-tmp-curl-output-race-on-orchestration-host]] — same host-sharing caution class; here it
  showed up as a coincidentally-named leftover file rather than a race on a shared output path.

## Actionable Takeaways
- For any future Android/TWA code review on this fleet: reach for the `openssl pkcs7` recipe above
  by default instead of treating a missing `keytool`/JDK as a review blocker.
- When a "Done when" checklist item names a live artifact URL, `curl` it twice (once early, once
  right before forming a verdict) rather than trusting a single stale read — especially on a task
  whose PR was opened only minutes before the review dispatch fired, since the same implementing
  session may still be actively finishing non-PR deliverables (a signed APK, an uploaded file).
