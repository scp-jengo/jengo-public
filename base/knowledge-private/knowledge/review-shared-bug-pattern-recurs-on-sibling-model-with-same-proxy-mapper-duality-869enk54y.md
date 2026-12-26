# Review check: a fixed "duplicated bug pattern" task can still miss a sibling MODEL with the identical mapper duality

**Confirmed:** 2026-08-22, task 869enk54y / PR #688 (seo-god, "Fix doubled-domain URL bug in 7 more services")

## The pattern

When a task's root cause is "a proxy-sync mapper stores a full permalink in a field named
like a bare slug" (here: `WordPressService.MapProxyPageToPage` sets `Page.Slug = dto.Permalink
?? dto.Link` for plugin-proxy-synced sites, while `MapToPage`/raw-REST sync sets `Page.Slug =
dto.Slug`, a genuinely bare slug), the fix task typically enumerates every *consumer* of that
one field on that one model (`Page.Slug`) and asks for a re-grep to catch stragglers. That
re-grep is usually keyed on the FIELD NAME + surrounding concatenation shape (`grep -rn
'\.Slug' ... | grep 'baseUrl\|websiteUrl'`), which only finds call sites operating on the
SAME model. It does not by itself surface a DIFFERENT model with an INDEPENDENT but
structurally identical proxy-mapper method exhibiting the exact same duality.

Concretely: `WordPressService.MapProxyPostToBlogPost` (a sibling of `MapProxyPageToPage`,
same file, ~40 lines apart) sets `BlogPost.Slug = dto.Permalink ?? ""` for plugin-proxy-synced
sites — the identical bug, just on `BlogPost` instead of `Page`. `XPublisher
.ResolveCanonicalUrl` (a completely different subsystem — the X/Twitter auto-publish channel,
not sitemap/broken-link/GSC/cannibalization/CWV/internal-links that the task's own bullet list
named) does `$"{siteUrl.TrimEnd('/')}/{post.Slug.TrimStart('/')}"` with zero absolute-URL
check. A grep for `.Slug` near `baseUrl`/`websiteUrl` variable names missed this because the
local variable here is named `siteUrl`, and because the task's own "Done when" checklist,
written before this file was known to be affected, never named it — the implementing PR's
own re-grep (which DID catch 2 other same-model stragglers, `FaqProposalService` and
`ServiceCatalogService`) still didn't reach across to the `BlogPost` model.

## How this was found

Not by re-running the same grep the PR author ran. Instead: a broader regex sweep for the
general SHAPE of the bug (`\$"\{...[Uu]rl...\.TrimEnd\(.\/.\)\}\/\{`) across the whole
`backend/` tree, independent of field name or variable name, turned up exactly 2 hits outside
the PR's own changed files: `KeywordRankingsController.BuildComparablePageUrl` (already
correctly guarded — confirmed safe) and `XPublisher.cs:250` (not guarded — confirmed live via
tracing `WpProxyPostDto.Permalink` → `MapProxyPostToBlogPost` → `BlogPost.Slug` →
`ResolveCanonicalUrl` → the first tweet of every auto-published X/Twitter thread).

## How to apply

When reviewing a "fix the same bug in N more places" follow-up task whose root cause is a
proxy/sync mapper writing an absolute URL into a bare-slug-shaped field:
1. Find every OTHER mapper method with the same `MapProxyXxxToYyy` shape in the same
   service file (grep the method name pattern, not the field name) — each one is an
   independent candidate for the identical duality on its own model.
2. Re-grep the shape of the bug (`baseUrl/websiteUrl + "/" + someField`, generalized to any
   `[Uu]rl.TrimEnd('/') + "/" + `-style concatenation), not just the specific field name the
   task's own bullet list names — a differently-modeled instance won't share the field name.
3. Trace forward from each hit to confirm the concatenated value can actually be absolute
   (find its producer, not just its consumer) before flagging it — a hit that's already
   guarded (like `KeywordRankingsController` here) is a false positive, not a finding.

## Cross-connections

Same family as [[a client-platform-scalar-snapshot-third-recurrence-datastatus]] and
[[review-parallel-login-endpoints-hardcode-cookie-lifetime-task45]] — a fix correctly applied
to every consumer of ONE producer/gate, but a sibling producer/gate with the identical defect
exists elsewhere and isn't reached by a consumer-side or field-name-keyed grep alone.
