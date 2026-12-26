---
name: seo-god-entity-richness-naming-trap-no-real-ner-1138
description: SEO God's ContentScorerService.ScoreEntityRichness() sounds like entity extraction but is actually a vague-phrase penalty detector - no real NER/entity-extraction exists anywhere in the codebase
metadata:
  type: project
---

While refining JengoWork task 1138 (named-entity-density scorer for SEO God's CitabilityScore, split from the task 790 CiteWP competitive analysis - see [[seo-god-citewp-competitive-analysis-cite-score-790]]), an Explore investigation confirmed SEO God has **zero real named-entity-recognition or entity-extraction code anywhere** - no NER library, no Python/JS NLP tooling, no capitalized-multi-word-phrase heuristic, no NuGet package for it in any `.csproj`.

The one method that sounds like it could already do this - `ContentScorerService.ScoreEntityRichness()` (`backend/SEOGod.Services/SEO/ContentScorerService.cs`, lines ~789-968) - does NOT extract or count entities at all. It's a negative/vague-phrase detector: it flags sentences matching a `VaguePhrasePattern` regex (`a lot of|various|many|several|...`) as lacking "specific, named entities." Its own code comment says it explicitly: *"a narrow, high-precision subset of true entity richness - the semantic version lives in the GPT-graded AEO pass."* `ContentScoringPrompt.cs` mirrors the same framing via an LLM judgment call, not extraction.

**Why this matters:** a future task/session working anywhere near "entity richness" or "entity density" in SEO God can easily assume `ScoreEntityRichness()` is reusable infrastructure because of the name overlap. It is not - it's an unrelated, narrower signal (penalizes vagueness) that happens to share vocabulary with the density-scoring need (rewards named-entity presence). Building a real entity-density scorer means starting from scratch with a lightweight capitalized-multi-word-phrase heuristic (matches `InformationGainScorer`'s existing static-method regex-heuristic pattern, e.g. `ScoreOriginalNumericData`) - not extending or reusing `ScoreEntityRichness`.

The only other partial entity-adjacent data source found: `StructuredDataAnalyzer.cs`'s JSON-LD parsing surfaces already-marked-up Organization/Person/Product names from schema.org markup already on the page - but this only covers a small, brand-centric subset (whatever schema markup already names), not prose entities generally, so it's at most a future supplementary signal, never a substitute for the heuristic.

See also [[seo-god-scorer-vs-checker-pattern-split-no-shared-html-parser-1136-1137]] for the broader architectural picture (scorer-component vs audit-checker patterns) this task's scorer needs to fit into.
