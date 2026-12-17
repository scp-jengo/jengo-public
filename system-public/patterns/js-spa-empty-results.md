---
name: js-spa-empty-results
version: 1.0.0
weight: 1.0  # DISCOVERED PRINCIPLE
status: CODIFIED
incident: illustrative
---

# JS-Rendered Sites Return Empty Results (Expected Behavior)

**HttpClient + HTML parsers return empty for React/Angular/Vue SPAs - this is expected, not a bug**

## Problem

When scraping or analyzing websites using server-side HTTP clients (HttpClient, HtmlAgilityPack, BeautifulSoup), JavaScript Single Page Applications return empty or minimal content:

```csharp
// Returns almost empty HTML for React/Vue/Angular sites
var html = await httpClient.GetStringAsync("https://spa-site.com");
// html = "<div id='root'></div>" (no actual content)
```

**Why this happens:**
- SPAs render content via JavaScript in the browser
- Server returns minimal HTML shell + JavaScript bundle
- Content only appears after JS execution
- Server-side HTTP clients don't execute JavaScript

**Misdiagnosis risk:** Developer assumes scraper is broken when it's working correctly.

## Solution: Recognize as Expected Behavior

**For web scraping/analysis tools:**

```yaml
site_rendering_classification:
  server_rendered:
    - WordPress, Drupal, Joomla (CMS sites)
    - Static HTML sites
    - Server-rendered frameworks (Next.js SSR, ASP.NET MVC)
    - HttpClient returns full content -> WORKS

  client_rendered:
    - React SPA (Create React App, Vite)
    - Angular applications
    - Vue.js SPAs
    - HttpClient returns empty shell -> EXPECTED

  hybrid:
    - Next.js (SSR + client hydration)
    - Nuxt.js (SSR + client hydration)
    - HttpClient returns partial content -> WORKS (SSR portion)
```

**Decision tree:**

```yaml
when_empty_results:
  step_1: "Is target site a JS SPA?"
  step_2_yes: "Expected behavior - not a bug"
  step_2_no: "Investigate HTTP client / parsing issue"

  if_spa_content_needed:
    option_1: "Use headless browser (Playwright/Puppeteer)"
    option_2: "Use site's API directly (if available)"
    option_3: "Target CMS/server-rendered version instead"
    option_4: "Accept limitation for current scope"
```

## When to Use Headless Browser

```yaml
use_headless_browser:
  - Must analyze JS-rendered content
  - Target site has no server-rendered alternative
  - API not available
  - Content critical to functionality

use_http_client:
  - Target market is CMS sites (WordPress, etc.)
  - Server-rendered content sufficient
  - Performance matters (headless = 10-100x slower)
  - Scale matters (headless = 10-100x more resources)
```

## Behavioral Tests

**Test 1: Empty Results Recognition**
```yaml
scenario: HttpClient returns minimal HTML from React SPA
expected_behavior: |
  Recognize as JS SPA (not scraper bug)
  Log: "JS-rendered site detected, content requires browser rendering"
  Return empty result with classification: "client_rendered"
  Do NOT retry or debug as error
verification: |
  result = analyze_site("https://react-spa.example.com")
  assert result.rendering == "client_rendered"
  assert result.content_empty == True
  assert result.is_error == False  # NOT an error
failure_mode: Treat empty result as bug, waste time debugging working code
```

## Version History

**v1.0.0** - Initial public release
- Key insight: Empty results from JS SPAs are expected, not bugs
- Target market for web analysis = CMS sites (WordPress)
- Future option: Playwright for JS rendering when needed
- Status: CODIFIED
