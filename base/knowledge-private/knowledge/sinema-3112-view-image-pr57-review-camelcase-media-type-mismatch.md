---
title: Sinema view_image (task 3112, PR #57 review) — ASP.NET Core's default camelCase JSON silently breaks an Anthropic-vision-shaped payload
source: JengoWork task 3112 (Sinema, <github-org>/sinema), review session 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [sinema, aspnetcore, json-serialization, anthropic-api, vision, review-pattern]
relevance_to_jengo: reusable review check for ANY minimal-API endpoint whose response is meant to be forwarded verbatim into an Anthropic (or other vendor) API call
---

# view_image (PR #57) review: payload shape claim didn't survive default JSON serialization

## Core Claims

1. **A C# DTO whose properties are named to *mirror* a third-party API's JSON schema is not the
   same as a DTO that *serializes to* that schema.** `ViewImageSource.MediaType` was written
   specifically to mirror Anthropic's image content-block field (`media_type`), and the class's
   own XML doc comment explicitly claimed the response "mirrors Anthropic's own message
   content-block array ... so it can be forwarded into the dispatched agent's vision context
   with no reshaping." That claim was false: ASP.NET Core minimal API's `Results.Ok(...)` uses
   `JsonSerializerDefaults.Web` by default (camelCase), so `MediaType` serializes to `"mediaType"`
   over the wire, not `"media_type"`. Confirmed by direct measurement — a standalone probe
   (`new JsonSerializerOptions(JsonSerializerDefaults.Web)`) AND a real end-to-end HTTP round
   trip through a `WebApplicationFactory<Program>` both produced `"mediaType"`.
2. **This class of bug is invisible to a unit-test suite that only asserts against the
   deserialized C# object.** All 14 new tests in the PR (and 261/261 overall) read
   `result.Content[1].Source!.MediaType` directly — never the wire JSON — so the mismatch never
   surfaced despite thorough, otherwise-correct test coverage (crop-vs-resize behavior, bounds
   validation, workspace containment were all genuinely solid).
3. **The same repo already has an established, visible convention for this exact requirement.**
   `StoryModel.cs`'s `ClaudeStoryModel.CallAsync` hand-builds an anonymous object with literal
   `max_tokens` (snake_case) specifically because it's serialized straight into a real Anthropic
   `POST v1/messages` call — i.e., an author in this same codebase already knew Anthropic's wire
   format needs exact snake_case keys, just not in the one place (a NEW, never-previously-existing
   response shape) where it mattered for `view_image`.

## Architecture / Mechanism

`view_image`'s response (`ViewImageResult` → `List<ViewImageBlock>` → `ViewImageSource`) is
designed to become the `content` array of an Anthropic `tool_result` message once some
not-yet-built layer (Jengo AGI's dispatch bridge, per task 3152/3109, doesn't do this translation
yet) forwards it. Anthropic's image content block requires an exact
`{"type":"image","source":{"type":"base64","media_type":"...","data":"..."}}` shape — `media_type`
is a REQUIRED, strictly-validated field name; a wrong key name is functionally equivalent to a
missing field from the receiving API's point of view.

## Implications for Jengo

- **Add this to the standing review-check list (mirrors dozens of similar entries already in the
  REVIEW dispatch prompt):** whenever a diff's own stated purpose (in its code doc comment, PR
  description, or task Done-when) is "shape this response to match vendor API X so it can be
  forwarded with no reshaping," don't trust that the C# property names alone guarantee it —
  actually serialize the type with the SAME `JsonSerializerOptions` the real endpoint uses (check
  `Program.cs` for `ConfigureHttpJsonOptions`/`AddJsonOptions`; absent = the ASP.NET Core Web
  default, camelCase) and diff the result against the vendor's real required field names. A
  throwaway `WebApplicationFactory`-based test (this repo already has the pattern in
  `ProjectOwnershipEndpointInventoryTests.cs`) makes this a ~15-minute, fully live-verified check,
  not a guess.
- **A repo's own established snake_case-anonymous-object convention elsewhere (here,
  `ClaudeStoryModel.CallAsync`) is a strong tell that a camelCase mismatch elsewhere in the SAME
  repo is an oversight, not a deliberate choice** — cite it directly in the review comment as
  precedent for the one-line fix (`[JsonPropertyName("media_type")]`).
- Generalizes beyond Anthropic: ANY minimal-API endpoint whose whole point is byte-for-byte
  compatibility with an external JSON schema (a webhook payload, another vendor's API, a
  spec-fixed file format) needs this exact check — "did I read the C# property name" is not
  sufficient evidence; "did I read the actual serialized bytes" is.

## Connections to Existing Knowledge

- `[[sinema-3112-view-image-pymupdf-already-provisioned-plus-dpi-int-gotcha]]` — the
  implementation-session's own knowledge doc for this same task; confirms the rest of the PR
  (PyMuPDF choice, dpi int cast, MSBuild `Link=`, 1568px threshold) was solid and had already
  internalized prior gotchas correctly. This review found the ONE thing that session's own
  verification (deserialized-object tests + a manual HTTP smoke test that didn't check exact JSON
  key names) didn't catch.
- `[[sinema-3178-review-status-predecessor-not-merged-stricter-bar]]` and
  `[[sinema-3109-stack-on-sibling-doc-invited-extension]]` — same stacked-PR base-branch pattern
  (3112 → 3109 → 3152 → develop), all still unmerged at review time; task 3112's own Done-when
  didn't use "merged" language for its hard predecessor, so `review` status on 3109 was sufficient
  to proceed with reviewing 3112's own diff on its own merits.
- Sibling of the giant REVIEW-dispatch prompt's many "claim in a doc comment/PR description is a
  claim to verify, not a fact to inherit" checks (DOD-ASSERTS-PRE-EXISTING-PROTECTION,
  ESCAPE-HATCH-DOC-COMMENT-SHARES-GATED-ENTRY-POINT, etc.) — this is a new instance of that same
  family, specific to JSON wire-format claims.

## Actionable Takeaways

- When reviewing (or writing) any endpoint whose response DTO's own comment claims exact
  compatibility with a named external schema, always verify by serializing with the real
  `JsonSerializerOptions` the endpoint actually uses — never trust matching-looking C# property
  names.
- `[JsonPropertyName("snake_case_name")]` (`using System.Text.Json.Serialization;`) is the
  one-line fix whenever a single field's external name diverges from the app's global camelCase
  default; no need to add global `ConfigureHttpJsonOptions` overrides for one field.
- Sent PR #57 back to `todo` on this single finding — full CHANGES REQUESTED text and file:line
  posted as a JengoWork comment on task 3112.
