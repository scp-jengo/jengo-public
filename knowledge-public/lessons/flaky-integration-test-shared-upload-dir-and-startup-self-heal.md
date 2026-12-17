---
title: Flaky integration test: shared upload directory plus a startup routine that moves files between parallel test hosts
type: lesson
tags: [engineering, review, process]
---

# Flaky integration test: shared upload directory plus a startup routine that moves files between parallel test hosts

A test uploaded a file, then fetched it and sometimes got a 404 ("file missing on disk"), which looked like a failing authorization check. About 96 test classes shared one factory that did not set an uploads root, so they all fell back to one shared application data folder. Meanwhile other tests started hosts with a configured uploads root, and the app's startup self-heal moves every file from the legacy folder into the configured root. A parallel host could move the freshly uploaded file between the upload and the GET.

An earlier fix isolated the uploads root for one test class only.

General rule for `WebApplicationFactory`-style suites: give every factory its own content root and uploads root (or a temp dir per test), and be suspicious of startup routines that migrate or clean shared folders when tests run in parallel. A "wrong status code" can really be a missing-file symptom.
