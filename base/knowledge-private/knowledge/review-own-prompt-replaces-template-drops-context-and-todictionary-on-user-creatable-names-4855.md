# Review of a user-prompt runner: free text replaces the template, so the context placeholders vanish (task 4855)

Task 4855, jengo-knowledge PR #49 (Marketing Machine v1: Brand Strategy map), reviewed after merge on 2026-10-05.
Fixes landed as PR #50 (merged to develop, not deployed at the time of writing).

## Finding 1 - own prompt replaces the template, brand sources never reach the model

`BrandBlockService.GenerateAsync` builds `prompt = (customPrompt ?? block.PromptTemplate).Replace("{{sources}}", ...)`.
For the block's own template that is right, because the template contains `{{sources}}`, `{{upstream}}` and the output
format. For an *own prompt* typed by an ordinary user the whole template is replaced by free text, so the replacements
find nothing to replace and the model receives only what the user typed. The page next to the prompt field said
"Je prompt draait op je eigen bronmateriaal" and its own placeholder example had no `{{sources}}`.

Why it survived: the 104 unit tests used a service whose HTTP factory throws, so no test ever looked at the text sent to
the model. The check "sources non-empty, else `add_source_material_first`" passed, which made the path look grounded.

How it was proven (cheap, no real model): run the merged API on a scratch SQLite + files root with
`OpenAI__BaseUrl` pointed at a ten-line stub HTTP server that records `messages[0].content`, upload a source containing
a sentinel string, call `/try` with a prompt without the placeholder, and test whether the sentinel is in the recorded
prompt. False before the fix, true after. In xUnit the same thing is a `HttpMessageHandler` that captures the request body.

Fix: when a custom prompt lacks `{{sources}}`, append a "Source material" block; a prompt that has the placeholder still
gets the sources exactly once (regression test).

**Review rule:** whenever a feature lets users supply their own prompt where the system normally supplies a template with
context placeholders (retrieval passages, upstream results, language, brand name), check what reaches the model when the
user's text has none of the placeholders. Grep for `customPrompt ??` / `userPrompt ?? template` followed by `.Replace(`.

## Finding 2 - `ToDictionary` keyed on a name that a plain CRUD endpoint lets users duplicate

`StatusAsync` did `folders.ToDictionary(f => f.Name, ...)` over the children of `/blocks`. `POST /api/projects/{slug}/folders`
has no uniqueness check and the table has no unique index, so any Write member (or agent/MCP key) can create a second
`/blocks/purpose`; after that `GET /api/projects/{slug}/blocks` throws `An item with the same key has already been added`
and the whole map returns 500 for that project. Reproduced live with one `curl`. Fix: group by name, oldest id wins, and the
single-folder lookup (`FindBlockFolderAsync`) orders by id so both agree.

**Review rule:** a dictionary built from names of rows that another endpoint can create freely is a latent 500.
Grep `ToDictionary(` in new services and ask which endpoint writes the key column and whether it enforces uniqueness.

## Smaller facts worth keeping

- The "normal project view" in jengo-knowledge (`ProjectPage.tsx`, 2300 lines) has no folder browser at all; only the new
  brand pages reference `folderId`. A requirement phrased "one click opens the folder in the project view" cannot be a link
  until that view exists. The implementer disclosed it; the reviewer should ask the owner whether inline folder content counts.
- Playwright `inner_text()` returns text after CSS `text-transform: uppercase`. A headline written "Generator-prompt" is read as
  "GENERATOR-PROMPT", so a `'Generator-prompt' in body` check reports a false negative. Use `text_content()` or compare
  case-insensitively. (Cost one wrong "prompt editor not visible" result before the screenshot showed it.)
- The read-only user gets correct 403s from the API on every write, but the page still shows all write buttons and a generic
  "Er ging iets mis." - the API does not tell the frontend the caller's scope, so the UI cannot hide them.
- The reference screenshot (`e:\downloads_archive\marketing system.jpg`) is not present on the orchestration host (no E: drive),
  so "compare side by side" cannot be done by a reviewer there; say so instead of claiming it.
- Harness recipe for a scratch jengo-knowledge instance: set `ConnectionStrings__Default`, `FileStorage__Root`, `OpenAI__ApiKey`,
  `OpenAI__BaseUrl`, `Urls`; first start prints the admin key; for non-admin test keys, insert key and membership rows directly into the scratch database.
  Run `vite --port N` with `VITE_PROXY_TARGET`; log in the browser with `localStorage.jk_session = <api key>`.
  Kill only the PIDs you started (netstat `:port LISTENING`).

## Links

- Related review checks: PARALLEL-IMPLEMENTATION-PATH-UNGATED and EF identity-map batch notes in the review prompt.
- [[marketing-machine-lou-4852-block-layer-design-14-blocks-definition-store-4916-jk-code-gaps]]
- [[marketing-machine-lou-4859-explanation-content-template-level-video-upload-ingests-into-brand-rag]]
- [[marketing-machine-lou-4961-own-hostname-refined-config-host-list-4959-owns-first-host-infra]]
