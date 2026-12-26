---
name: seo-god-adhoc-vision-ocr-no-unified-abstraction-936
description: SEO God has two independent, ad-hoc AI-vision call sites and no shared vision abstraction or BYOK support for images
type: reference
date: 2026-08-29
---

# SEO God: no unified AI-vision abstraction, two ad-hoc implementations

**Context:** Refining task 936 (SEO God, board 5) — "add screenshot upload + OCR/vision text
extraction to the testimonial wizard" — required finding a vision-call precedent to point the
implementer at. There isn't a single shared one.

## What exists

- **`backend/SEOGod.Services/AI/OpenAIService.cs`** — the shared "direct GPT completions"
  service, explicitly documented as the reuse point for features needing GPT calls. It is
  **text-only**: no `image_url`/`byte[]` handling anywhere in the file. It DOES implement BYOK
  (resolves the calling user's own OpenAI key via `IOpenAiKeyService.GetDecryptedKeyAsync(userId)`,
  falling back to the platform key), model `gpt-4o-mini`.
- **`backend/SEOGod.Services/AI/ImageGenerationService.GenerateAltTextAsync`** — vision call #1.
  Takes an image **URL**, fetches it over HTTP, converts to a base64 `data:` URL
  (`TryBuildImageDataUrlAsync`, 20MB cap), sends as `image_url` content to `gpt-4o-mini` via a raw
  `HttpClient` POST to `api.openai.com/v1/chat/completions`. Platform key only
  (`configuration["OpenAI:ApiKey"]`), no BYOK.
- **`backend/SEOGod.Services/AI/AIMetadataService.GenerateWithGPT4oAsync`** — vision call #2.
  Takes an already-in-memory **uploaded `byte[]`**, base64-encodes it directly (no URL fetch),
  same `image_url` content shape, model `gpt-4o`. Same file has a Gemini-vision sibling
  (`GenerateWithGeminiAsync`). Also platform key only, no BYOK.

Both vision call sites build their own `HttpClient` + raw JSON payload independently of
`OpenAIService` — there's no `IVisionService`/`IAiProvider` interface unifying them, and neither
goes through the BYOK key resolution that `OpenAIService` already has.

## Why this matters

Any new feature needing OCR/vision from an **uploaded image** (not a URL) should model on
`AIMetadataService.GenerateWithGPT4oAsync` — it's the closer-fit precedent, since it already
handles the bytes-in-memory case a file-upload endpoint produces natively (no wasted URL
round-trip). `ImageGenerationService`'s URL-fetch variant is the wrong template for an
upload-driven feature.

Before adding a third ad-hoc copy of this pattern (as task 936 will), consider whether it's
finally worth extracting a shared `IVisionService` — three independent copies of the same
base64-encode-and-post-to-gpt4o logic is the point where the duplication starts costing more than
the abstraction would. Not blocking task 936's scope, but worth flagging in a future refactor
task if a fourth vision call site appears.

**How to apply:** When refining or implementing any SEO God ticket that needs image-in,
text/analysis-out AI processing, check `AI/AIMetadataService.cs` and `AI/ImageGenerationService.cs`
first — don't assume `OpenAIService` covers it (it's text-only) and don't build a fourth
independent copy without at least considering consolidation.

See [[seo-god-testimonial-review-schema-931-pr753-review]] (the memory this follow-up task chains
from) and `seo-god-repo-locations-and-prod-url.md` (confirms `C:\buildagents\seo-god` is the
current clone, not `C:\projects\seo-god`).
