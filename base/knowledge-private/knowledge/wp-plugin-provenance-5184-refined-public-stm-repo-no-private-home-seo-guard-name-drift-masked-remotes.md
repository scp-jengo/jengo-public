# Provenance-tooling ticket 5184: public STM repo has no private home, "SEO Guard" name drift, masked git remotes

**Task:** JengoWork 5184 (Translation Manager WP plugin), refined 2026-10-09. Value 8, effort 21, risk 25, intent_confidence 75. Original Dutch ticket and an unverified plugin inventory are attached to the task.

## What the refinement found
- **"Private manifest outside the distribution" needs a home that is not the plugin repo.** The pilot plugin's repo (owner/simple-translation-manager) is PUBLIC and has no LICENSE file on master (readme.txt and the plugin header say GPLv2 or later). A private provenance manifest (marker symbols, files, commits) cannot be committed beside the plugin. The spec names a separate private repo with the path in per-plugin config, and requires the tool to refuse writing the manifest inside the plugin repo or the ZIP. 
- **A named product can be a speech-to-text drift.** The ticket says "SEO Guard"; no such plugin exists in any local clone. The only match is "SEO God" (owner/seo-god, wordpress-plugin/seo-god, MIT, board 5). Assumed and flagged in the ticket comment; not persisted to speech-aliases until confirmed.
- **Nine plugins, eight repos, mixed licenses and rights holders.** GPL v2+, GPL-2.0-or-later, MIT, "Private", and none; authors include client-owned and third-party names as well as our own. A per-plugin config must carry the expected license and rights holder; one global value would write wrong copyright lines. Embedded drifted copies of STM and SEO God sit in other repos (see simple-translation-manager-canonical-repo-vs-vendored-copies.md).
- **Overlap with siblings is the real scope risk.** #5182 (todo, draft PR #44) plans bin/ tooling in STM (manifest generator, comparison tool, release record) and #5144 plans the scanner and finding importer. 5184 is the generalization, so both are written as HARD PREDECESSORS: reuse their tooling, build no parallel tool or second scanner.

## Ops lessons
- The 2485-char description cap forced six trim passes on a nine-checkbox English spec. Measure with Python right after the first draft and move bulky detail (inventory table, original text) into task attachments instead.
- `GET /api/v2/task/<hash id from the task URL>` returns the SPA index.html with HTTP 200; use the numeric task id.

## Reuse
For any "mark/track the origin of our code" ticket: check repo visibility and license file first, verify every named product exists, and read the sibling tickets' planned tooling before accepting "repository-independent" at face value.
