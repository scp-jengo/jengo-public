---
title: jengo-components extraction cluster — a task's stated source repo can be wrong entirely, not just a wrong drive letter; COMPONENTS.md's Source column can resolve it
date: 2026-08-25
category: clickup-refinement
status: active
---

## Context

Refining JengoWork task 718 ("jengo-components: Build ModelRouter to dotnet/agents"), one of
the sibling tasks in the [[jengo-components-extraction-cluster-hard-predecessor-676]] cluster.
The task description said: "Extract or build the model routing logic (cheap vs expensive model
selection based on task complexity) from jengo-agi into jengo-components/dotnet/agents/. Source:
<jengo-root>-agi\Services".

## What was already known vs. what was new

The cluster's parent doc already documented that every sibling task cites a stale `E:\` drive
letter (should be `<jengo-root>-agi\...` on this machine) — a cosmetic path bug, same repo,
same file, different drive prefix. This task looked like another instance of that same bug at
first glance.

It wasn't. `<jengo-root>-agi\Services\` was confirmed to exist and was searched thoroughly
(grep for `cheap`, `expensive`, `complexity`, `sonnet`, `opus`, `haiku`, `--model`) — no file in
that directory does complexity-based model tiering at all. `AgentCoordinator.cs` has exactly one
mechanism in this space: a single global hot-swappable `CliModel` string (`"sonnet"` by default),
set once via a dashboard/API call and applied uniformly to every dispatched agent — no per-task
complexity analysis, no cheap/expensive split. The described feature genuinely does not exist in
jengo-agi.

## The resolution

`jengo-components/COMPONENTS.md` (the pre-seeded planning catalog already flagged elsewhere as
unreliable for *category* assignment — see [[jengo-components-catalog-vs-task-category-mismatch-704]])
turned out to be reliable for the *Source* column on this row: under `## dotnet/agents` it listed
"ModelRouter + CircuitBreakerLLMService | `client-manager/ClientManagerAPI/Services/ModelRouting/`
| production | JSON config model tiers, Polly circuit-breaker, Ollama local provider" — a
completely different repo (`owner/client-manager`) than the task body named. Fetching
that path via the GitHub API (repo tree + raw file contents, since no local clone of
client-manager exists — the one local folder under that name was an empty unattached git init
with zero commits) confirmed a real, production-quality component: `ModelRouter`, `ModelSelector`,
`ModelPricing`, task-name-to-tier config (`model-routing.config.json`), and multiple `ILLMProvider`
implementations (OpenAI, Anthropic, Ollama) — exactly the "cheap vs expensive model selection
based on task complexity" the task asked for, just sourced from the wrong project in its own body.

Coupling check (same due-diligence [[jengo-components-extraction-source-coupling-decoupling-pattern-703]]
prescribes for every sibling): `ModelRouter`/`ModelSelector`/`ModelUsageStatsService` constructors
take only `IConfiguration` + `ILogger<T>` — no `DbContext`, unlike `TokenBalanceService`. The one
outside-folder reference is a POCO pair (`ModelUsageStats`/`ModelUsageSummary`) living in
`ClientManagerAPI/Models/` rather than inside the `ModelRouting/` folder itself — a much smaller
gap than a DbContext dependency, resolved by moving the two classes in-folder as part of the copy.

## The pattern to reuse

When a `jengo-components: Extract/Build X` task's stated source doesn't actually contain the
described feature (not just at the wrong drive letter, but genuinely absent from that codebase
after a real grep — search for the feature's own vocabulary, not just the component name):
1. Don't conclude the task is unbuildable or needs `needs input` — check `COMPONENTS.md`'s own
   `Source` column for a row matching the component name. It was authored by scanning multiple
   real Jengo/a client project projects up front and can correctly point at a different repo than
   whatever the individual task body (written separately, possibly by an agent that only looked
   at jengo-agi) assumed.
2. Verify the alternate source for real via the GitHub API (`gh api repos/<owner>/<repo>/git/trees/<branch>?recursive=1`)
   rather than assuming a local clone exists — client-manager's local folder here was a decoy: a
   directory with the right name but zero git history, not the real repo.
3. GitHub multi-account gotcha hit again here: the ambient `GH_TOKEN` resolves to `<ambient-account>`
   and 404s on repos it can't see; `gh auth switch --user X` fails with stale keyring creds. The
   working pattern is inline substitution per call: `GH_TOKEN=$(gh auth token --user <owner-account>)`
   piped into `curl -H "Authorization: token $GH_TOKEN" ...` — confirmed against `owner`
   (client-manager) and `<github-org>` (jengo-components) in the same session.
4. Run the same coupling check ([[jengo-components-extraction-source-coupling-decoupling-pattern-703]])
   against the *real* source once found — don't assume it's automatically clean just because it
   wasn't the DbContext-coupled case once before.
5. Name the correct source explicitly in the refined Technical notes, and say plainly that the
   task's original stated source was wrong and why (grepped and confirmed absent) — the next
   agent (implementer) must not re-trust the original "Source:" line in the task body once a
   refined description with the corrected path exists.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — parent cluster doc; already
  documented the "wrong drive letter" flavor of source-path bug this doc's finding is a more
  severe sibling of.
- [[jengo-components-catalog-vs-task-category-mismatch-704]] — established COMPONENTS.md is
  unreliable for category; this doc adds the flip side, that its Source column can be the
  correct tiebreaker precisely when the task body's own claimed source is empirically wrong.
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — the coupling-check
  step still applies once the real source is found; this component passed cleanly (no DbContext),
  unlike TokenBalanceService.

## Reconfirmed (2026-08-26, task 705 — "Extract Chat (SSE+TTS+voice) to react/chat")

A third flavor of "wrong stated source," distinct from both 718's "named repo has no such
feature at all" and 702's "named repo has it, but it's irreducibly domain-specific." Task 705
described extracting a chat UI with "SSE streaming, text-to-speech toggle, voice input, message
history — most complete chat UI in the stack" from JengoWork board 6 ("Meeting Agent" →
`<github-org>/jengo-live-meeting`). That repo DOES have a chat UI (`public/index.html`, a real
working feature) — but it is plain text-only: no `EventSource`/SSE, no `speechSynthesis`/TTS, no
`SpeechRecognition`/voice input anywhere in the file. The stated source is superficially
plausible (a live *meeting* agent sounds exactly like the kind of app that would have voice/TTS)
but empirically wrong for every one of the three named features, not just missing one.

`COMPONENTS.md`'s own `react/chat` row already had the correct source before this session:
`jengo-web/frontend/src/components/Chat.tsx` — a real 1000+-line component with genuine SSE
streaming (`streamChat` in `lib/api.ts`), sentence-boundary-queued TTS playback, and
MediaRecorder+AnalyserNode voice input with silence-detected auto-submit. Present on `master`
(jengo-web's default branch) as well as `develop`, so — unlike 717 — no branch-merge
predecessor was needed here.

Unlike 718 (clean `IConfiguration`/`ILogger`-only coupling) this component needed BOTH
corrections at once: wrong source repo (this doc's pattern) AND real decoupling work (703's
pattern) — `Chat.tsx` imports `Message.tsx`, which pulls in `ComponentRenderer.tsx` for
jengo-web's generative-UI/tool-call rendering, plus `Conversation`/`ARRLayer`/
`PersonalizationSettings`/`activeJobs` types that don't belong in a generic library component.
The refined spec named the split explicitly: keep the SSE/TTS/voice mechanics (genuinely
generic — the ARR/phase SSE event handling is already optional, gated behind `?.`), replace the
product-specific props with a minimal generic shape, and swap the ARR/ComponentRenderer message
rendering for a plain markdown bubble.

**Takeaway:** a plausible-sounding named source repo having *a* version of the described feature
is not enough — grep the actual file for the SPECIFIC technical claims in the ticket
(`EventSource`/SSE, `speechSynthesis`/TTS, `SpeechRecognition`/voice, etc.) before trusting the
task body's source, even when nothing about the repo name looks obviously wrong.

## Reconfirmed (2026-08-26, task 706 — "Extract SSE streaming client to react/chat")

The third `<github-org>/jengo-live-meeting` ("Meeting Agent") sibling on JengoWork board 6, and the
third-for-third wrong on that specific board (705 Chat, 706 this task, 707 DailySummary all cited
Meeting Agent and were all wrong). Task 706 asked to extract "the SSE fetch wrapper with reconnect
logic from Meeting Agent" — re-confirmed empirically absent: the whole repo tree (20 files) has no
file name matching sse/stream/chat/client/event, and a content grep of `public/index.html` and
`server.js` for `EventSource`/`event-stream`/`reconnect`/`sse` returned zero hits.

`COMPONENTS.md`'s `react/chat` section lists THREE separate rows sourced from two different repos
— not one: `Chat (SSE streaming + TTS + voice)` → `jengo-web/frontend/src/components/Chat.tsx`
(705's target), `ChatInput (multi-mode + attachments + voice)` →
`client-manager/ClientManagerFrontend/src/components/chat/ChatInput.tsx` (unclaimed as of this
session), and `SSE Streaming Client (streamChat)` → `jengo-web/frontend/src/lib/api.ts` — the
correct source for 706. This is a new sub-pattern: COMPONENTS.md can decompose ONE underlying
capability area into multiple standalone catalog rows sourced from the SAME file/function, so two
different sibling tickets (705, 706) can independently reference the exact same underlying code
(`streamChat`) without either task body mentioning the other.

**New finding beyond "wrong repo": a claimed BEHAVIOR DETAIL can be fictional even when the
general feature is real.** Once redirected to the correct source, `streamChat` in
`jengo-web/frontend/src/lib/api.ts` is a genuine, working fetch-based SSE parser (`ReadableStream`
reader, partial-line buffering, `[DONE]` sentinel, rich event-type switch) — but it has **zero**
reconnect/retry/backoff logic anywhere, despite the task title explicitly naming "reconnect logic"
as something to extract. Grepped the whole file for `reconnect`/`retry`/`backoff`/`EventSource`/
`AbortController` — no matches. The refined spec named this explicitly and scoped auto-reconnect
as **new functionality to build**, not something to extract, rather than silently dropping the
requirement or fabricating a claim that the source already does this.

**New procedural move: coordinate with an already-refined sibling via a comment, not a rewrite.**
Because 705 (refined the same day, earlier in the session) already scoped its own Done-when to
include "a self-contained ... SSE client" as an inline part of the Chat component — using the same
`streamChat` source — building 706 without cross-referencing 705 risks two independent PRs each
writing their own copy of the same SSE parser. Rather than editing 705's already-refined
description (a full-body PUT is destructive and out of scope for this task), the fix was a single
additive ClickUp comment posted to 705 noting that 706 extracts this same logic as a standalone
module and that 705's implementer should import it instead of duplicating the parser. See
[[jengo-components-extraction-guardrail-vs-client-split-682]] for the established precedent that a
same-source-file sibling isn't automatically a duplicate — this is the same principle applied one
step further: not just "don't assume overlap means redundancy," but "when real overlap exists,
close the loop with a comment rather than a description rewrite."

## Reconfirmed again (2026-08-26, task 707 — "Extract DailySummary email template to dotnet/notifications")

A cleaner, total-absence variant of the same board-6 mistake as 705, not a partial one. Task 707
also named "Meeting Agent" (`<github-org>/jengo-live-meeting`) as source for a daily digest HTML
email builder + wall-clock scheduler. Unlike 705 (repo had *a* version of the feature, just
missing the advanced parts), `jengo-live-meeting` has **zero** email/SMTP capability of any kind
— `grep -ril "smtp\|mailkit\|nodemailer\|sendmail"` across the whole repo returns nothing. The
real component (`DailySummaryService.cs` + `DailySummarySchedulerService.cs`) lives in
jengo-agi, confirmed both by direct file search (found instantly under
`<jengo-root>-agi\Services\`) and by `COMPONENTS.md`'s own `dotnet/notifications` row,
which already named the correct source before this session — a third positive calibration case
for "trust `COMPONENTS.md`'s Source column once a task's own stated source is grepped and found
empirically absent," alongside 718 (ModelRouter/client-manager) and 705 (Chat/jengo-web).

**New generalization:** JengoWork board 6 ("Meeting Agent") is not a one-off mismatch — it now
has two confirmed wrong-source sibling tasks in a row (705, 707) out of its three
`jengo-components` extraction tickets (705/706/707). A ticket living on a board whose name
describes a *specific* app (here, a live meeting assistant) invites an author to assume that
app is also the source of a *generic-sounding* capability (chat UI, email digest) it never
actually built — worth treating "board name suggests an unusually specific single-purpose app"
itself as a mild prior toward checking `COMPONENTS.md`'s Source column early, rather than
grepping the named app first and only falling back to `COMPONENTS.md` after a negative result.

**Coupling, once the real source was found:** same "inject small interfaces" shape as 703/680/690
— `DailySummaryService`'s constructor takes jengo-agi's concrete `TaskOutcomeHistoryService`
(returns `TaskOutcomeRecord`, a jengo-agi-specific data shape) and `EmailService` directly. Both
decouple via small interfaces rather than dragging the concrete classes along — and `EmailService`
itself is a *separate*, already-catalogued `dotnet/notifications` row with its own future
extraction task, so (same resolution as 690's `SecretStore` case) it is NOT named as a hard
predecessor; the fix just injects an interface shaped like its `SendAsync` method instead of
waiting for its own extraction to land. The scheduler class itself (`DailySummarySchedulerService`)
needed zero changes — it only depends on the summary service + `ILogger`, already fully generic.
