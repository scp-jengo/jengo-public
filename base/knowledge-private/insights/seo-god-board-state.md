# SEO God Board State

**Project:** SEO God (seo-god repo at C:\projects\seo-god)
**ClickUp List:** 901215927087
**Last Full Review:** 2026-04-24 (S324)

## Current State

**April 19 release** merged develop→main (PR #465). Major batch: WP plugin Test Connection fix, auth first-click fix, health modal toast, content browser improvements, dbcontext race fix, pagination, favicons.

**Develop is 10 commits ahead of main** as of April 24. A new release is ready when the owner wants it.

---

## Develop Ahead of Main (April 24)

| Commit | Feature | Notes |
|--------|---------|-------|
| `80aad41` | fix: site.webmanifest MIME type | Minor. Prod-quality fix. |
| `744d21b` | fix(tests): re-include BatchFixControllerTests | Quality. Tests were excluded; restored. |
| `6e32b05` | feat: content scorer (PR #455) | New feature. See below. |
| `72aa817` | feat: content browser clean (PR #454) | UI cleanup |
| `2def396` | Replace Vite favicon with branded icon set (PR #456) | New favicons (PNG+SVG, all sizes) |
| `cdc96c9` | fix: dbcontext race condition (PR #457) | Stability fix |
| `bc14e3b` | feat: server-side pagination for content lists (PR #466) | Performance |

### Content Scorer (PR #455) -- significant new feature

Implemented as a **WordPress plugin component**, not a React SPA page. Correct architecture for a tool that helps users score content inside the WordPress editor.

| Component | File |
|-----------|------|
| Backend API | `ContentScorerController.cs`, `ContentScorerService.cs` |
| WP plugin JS | `wordpress-plugin/seo-god/assets/js/content-scorer.js` |
| WP plugin PHP | `wordpress-plugin/seo-god/includes/optimizer/class-content-scorer.php` |
| WP plugin CSS | `wordpress-plugin/seo-god/assets/css/content-scorer.css` |

No dedicated React page -- the scorer runs in the WordPress editor context. Full-stack implementation.

---

## In Testing / Live (merged to main as of April 19 release)

These were in the previous "In Testing" list and are now deployed to main:

| Task ID | Name |
|---------|------|
| 869cy7w2a | URL FAQ Sync to WordPress |
| 869cy7h1e | Media upload fix |
| 869cxc1zv | WP Content list improvements |
| 869cvza9y | FAQ appearance settings |
| 869cvzb2k | Article CPT managed in dashboard |
| 869cvz8w3 | Article CPT hierarchical URLs |
| 869cvz9an | WooCommerce FAQ widget |
| 869cvz9mt | WordPress plugin pagination |
| 869cvz9fu | Multilingual support |
| 869cvz954 | Knowledge base page |
| 869ct24uz | DOCS local dev setup |
| 869ct24uw | WP App Password UX |
| 869ct24up | Health card 404 silent fail |
| 869crubed | Token packages empty |
| 869cru8gr | WP callback blank page |
| 869cr0ute | Blog editor media upload FK |
| 869ck7dvh | Crawler only finds homepage |
| 869ck7dt1 | SEO analysis apply |
| 869ck3j1c | PDF SEO Report |
| 869ck3j15 | Core Web Vitals monitor |
| 869ck3j13 | Broken link crawler |
| 869ck3j0v | Cannibalization detector |
| 869ck3j0g | SEO Score Trend Alerts |
| 869ck3j0b | One-Click SEO Fix |
| 869ck3j03 | AI Content Refresher |
| 869ck3hzz | AI Title A/B Tester |
| 869ck3hzy | Content Cluster Builder |
| 869ck0tek | AI Blogs generate button |

**User verification status:** unknown (not web-searchable from my side).

---

## Active Backlog (Blocked)

| Task ID | Name | Reason Blocked |
|---------|------|----------------|
| 869cy87c9 | STM: admin UI gaps | No STM base code in repo |
| 869cy7zhn | STM: 6 improvements | No STM base code in repo |

---

## Known Technical Debt (still in develop)

1. **AlertDetectionService email sending** -- `emailEnabled` stored but email dispatch is TODO. Alerts visible in UI, no emails sent.
2. **Title A/B Tester background job** -- model exists, records created, but no background job reads GSC CTR after 14 days to populate `CTRAfter`.
3. **FreeTierService DI gap** -- registered in Program.cs; may not be injected in all consuming controllers.
4. **SubscriptionController webhook** -- `HandleSubscriptionUpdated` / `HandleSubscriptionDeleted` are logging stubs.

---

## Common Failure Patterns (agent PR review checklist)

1. Backend done, frontend skipped
2. Service registered in DI but never consumed
3. Endpoint stub not wired
4. TODO comment in critical path
5. Feature placed in wrong page
6. Background job missing
7. Workaround instead of root fix

---

## Key Files Reference

| Concern | File |
|---------|------|
| Token balance perf | `backend/SEOGod.Services/TokenBalanceService.cs` |
| SEO Alerts | `backend/SEOGod.API/Controllers/AlertsController.cs`, `backend/SEOGod.Services/Background/AlertDetectionService.cs` |
| Batch fix | `backend/SEOGod.API/Controllers/BatchFixController.cs`, `frontend/src/pages/SEOAnalysisPage.tsx`, `frontend/src/pages/URLsPage.tsx` |
| Content refresh | `backend/SEOGod.Services/AI/ContentRefreshService.cs`, `frontend/src/pages/AIBlogsPage.tsx` |
| Title A/B | `backend/SEOGod.API/Controllers/TitleVariantController.cs`, `frontend/src/pages/KeywordRankingsPage.tsx` |
| Token packages | `backend/SEOGod.API/Controllers/PaymentController.cs`, `frontend/src/features/payment/TokenPackagesDisplay.tsx` |
| Subscription checkout | `backend/SEOGod.API/Controllers/SubscriptionController.cs`, `frontend/src/features/payment/StripeCheckoutButton.tsx` |
| Content cluster | `backend/SEOGod.API/Controllers/ContentClusterController.cs`, `frontend/src/pages/ContentClusterPage.tsx` |
| Content scorer | `backend/SEOGod.API/Controllers/ContentScorerController.cs`, `wordpress-plugin/seo-god/includes/optimizer/class-content-scorer.php` |
