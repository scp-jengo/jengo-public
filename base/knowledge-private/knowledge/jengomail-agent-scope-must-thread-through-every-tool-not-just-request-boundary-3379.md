---
name: jengomail-agent-scope-must-thread-through-every-tool-not-just-request-boundary-3379
description: a scoped/constrained entry point into AgentService's shared tool loop must check its scope inside every tool-call site that touches account/action data, not just once when the request comes in
metadata:
  type: project
---

Task 3379 (scoped API keys, PR #34, `<github-org>/jengomail`) added a second entry point into `AgentService`'s LLM tool loop (`StartViaApiKeyAsync`, alongside the existing `StartOrContinueAsync`/`StartMailboxProcessorAsync`), constrained to a subset of accounts + action types. The naive design — validate the request's named `accountId` against the key's scope once, at the controller boundary, then hand off to the normal agent loop — is insufficient and was caught before shipping: `AgentService`'s tool loop lets the LLM itself pick which account/tool to call next (`list_accounts`, `search_messages`, `semantic_search_mail`, any write tool), so a single request-boundary check only constrains the *first* accountId, not what the model does inside the loop.

The fix that actually closes this: snapshot the scope onto the `AgentRun` itself (`AllowedAccountIdsJson`/`AllowedActionTypesJson`, null = unrestricted for normal chat/mailbox-processor runs) and check it at **every** site inside `AgentService.ExecuteToolAsync`/`HandleWriteToolAsync` that resolves an account or creates a `Proposal` — not just once. Concretely: the shared `Account()` helper (covers every tool with an `accountId` param), `list_accounts`, `semantic_search_mail`'s candidate-account filter, and `HandleWriteToolAsync`'s action-type check (before any `Proposal` row is created, so a `PolicyService.always_approve` policy can never bypass an out-of-scope action). A scope check needs to live at every one of these, not a single gate the caller passes through once.

**Why this matters for task 3380** (MCP server, `jengomail-mcp-server-3380-depends-on-3379-api-keys.md`): it will very likely add a *third* entry point into this same tool loop. Don't assume "the API key already validates scope" is transitively true for a new caller — re-verify that whatever scope model 3380 introduces (if different from 3379's account+action-type shape) is threaded through the same set of sites, or reuse `AllowedAccountIdsJson`/`AllowedActionTypesJson` on `AgentRun` directly rather than inventing a second scope mechanism.

Related: `jengomail-proposal-pipeline-reusable-for-ai-api-key-access-3379.md` (the pre-implementation architecture note this ticket was refined from), `jengomail-mcp-server-3380-depends-on-3379-api-keys.md`.
