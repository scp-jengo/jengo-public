---
title: Two independently-plausible root causes for one bug — trace the symptom's actual render path first
source: task 869ej9q91 (a client Insights, "Limited Editions &amp; One-offs" category name)
type: pattern
date_integrated: 2026-08-15
tags: [refinement, root-cause-analysis, wordpress, html-encoding, sub-agent-delegation]
relevance_to_jengo: refinement/review sessions routinely delegate codebase investigation to a background Explore/general-purpose agent while continuing to grep/read in parallel — this documents a concrete case where the parallel manual investigation converged on a real but wrong root cause before the delegated agent's more thorough pass returned the actual one, and the correct recovery when a same-session PUT has already landed.
---

# Two independently-plausible root causes — trace the symptom's render path first

## Core Claim

When a bug report describes a **visible symptom at a specific live location** (e.g. "a category in WordPress is still named X"), a codebase can contain more than one place that plausibly explains it — a genuinely real, clean, self-consistent bug in a *data pipeline* feeding that location, and the actual bug in the *render path* that produces the location itself. Both can be real defects. Only one reproduces the reported symptom. Manual investigation that starts from "grep for the suspicious pattern" rather than "trace what code executes when a user requests that exact page" is biased toward finding the pipeline bug first, because pipeline code is smaller, more self-contained, and easier to pattern-match against a sibling that does it "right" (making it *feel* confirmed).

## What Happened

Task 869ej9q91: a WordPress category page shows "Limited Editions &amp; One-offs" instead of "Limited Editions & One-offs" — a literal double-encoded ampersand on the live site.

**My own parallel investigation** (grep + read, done concurrently with a delegated Explore-style agent) found: `WordPressSyncService.cs`'s `PullCategoryFromWordPressAsync` assigns `category.Name = wpTerm.Name` directly, skipping the `DecodeHtml()` call that the sibling `PullTypeFromWordPressAsync` already applies to WP titles, and that `CompareCategoriesAsync` already applies to category names in its own comparison path. This is a **real bug** — clean, single-line, matches an established sibling-function pattern exactly. I drafted and PUT a refined ClickUp description naming this as the root cause.

**The delegated background agent**, given more time and a broader prompt, found the actual cause: `wordpress/theme/taxonomy-bcc_category.php` reads `$term->name` / `$sc->name` / `$t->post_title` — WordPress's **raw, already-entity-encoded** stored values — and then runs them through `esc_html()` before printing, which HTML-escapes the already-encoded string a second time. The browser then decodes one layer of entities and displays the leftover `&amp;` literally. This is the render path that runs on every visit to that category page — the C# pull path only runs when a category is pulled WP→Hazina, which is not what happens on a normal page view.

Both bugs are real. Only the PHP template bug reproduces the reported symptom. The C# gap is a genuine but separate latent issue (would only surface data corruption if/when a category is ever pulled from WP into Hazina).

## Why the manual pass converged on the wrong one

- The C# codebase already has an established idiom (`DecodeHtml()`) with several correct call sites and one incorrect (missing) one — a "one function forgot the helper everyone else uses" bug is exactly the shape manual grep-and-compare investigation is best at finding fast, and finding it fast made it feel sufficient.
- The actual bug lived in a different repo layer (PHP theme template, not the C# sync service) that the initial search didn't reach because the initial framing ("sync... by encoding", per the ticket's own wording) pointed toward the sync service specifically.
- Nothing about the C# finding was wrong on its own terms — it just didn't answer "what code runs when a browser requests this exact page," which is what the reported symptom actually depends on.

## The generalizable rule

Before trusting a root-cause finding for a "renders wrong on page X" bug: identify the exact template/component/handler that executes for that specific page request, and check whether *that* code path already explains the symptom on its own, before accepting a data-pipeline explanation that requires an extra unstated step (a sync/pull operation) to connect it to what the user actually saw. If a delegated investigation agent is still running, don't PUT a description based on a pipeline-layer finding alone — wait for or at least check the broader investigation before writing Technical notes that could misdirect the implementer to the wrong file.

## Recovery when this is caught late (already applied here)

This session's refinement description had already been PUT with the wrong root cause when the background agent's report landed. Per the skill's existing Phase-4 pitfall for late-arriving sub-agent findings (`clickup-refinement.md`, "a delegated background sub-agent's results can arrive AFTER this Phase-4 PUT already succeeded"): re-GET the task's live status first. It was still sitting at `refined`, unclaimed by any implementer — so the correct action was to fold the corrected finding into a new description via the normal Phase-4 flow (re-PUT), not to leave the wrong Technical notes in place or bolt on a hedged comment. Had the task already advanced past `refined`, the right move would have been a hedged additive comment instead, per that same pitfall. No skill change was needed — the existing pitfall already covered the recovery correctly; what was missing was the upstream discipline of not finalizing a description from a partial parallel investigation while a broader one was still in flight.

## Connections to Existing Knowledge

- `jengo-system-private/skills/clickup-refinement.md` — "A delegated background sub-agent's results can arrive AFTER this Phase-4 PUT already succeeded" pitfall (task 869ehnavq precedent) — this is a second, confirming occurrence of that exact recovery path.
- a client "dual-render owner" family of findings (homepage, hero-cinema, category page React island) — same project has a recurring pattern of a server-rendered PHP path and a React-hydrated path both needing the same fix; this task's Done-when explicitly covers both for the same reason.
