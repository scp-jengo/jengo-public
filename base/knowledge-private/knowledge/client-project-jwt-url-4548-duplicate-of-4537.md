---
title: Same security-scan batch produced two tickets on identical code: the narrower one duplicates a broader already-refined sibling
source: Security-scan refinement batch (client project)
type: discovery
date_integrated: 2026-09-30
tags: [security, refinement, duplicate-detection, jengowork-status-gate]
relevance_to_jengo: A concrete instance of the reverse partial-overlap pitfall (new ticket is a subset of an already-refined sibling) combined with the JengoWork status-gate constraint on closing duplicates.
---

# A same-batch security finding can duplicate an already-refined sibling on the exact same code

## Core Claims

1. One finding reported an authentication token passed as a URL query parameter for image loading, risking leakage via logs, history and Referer headers. The pattern was real, confirmed by search.
2. It targeted the same backend code as another ticket in the same batch (missing authorization on image download endpoints, already refined): both frontend call sites route through one service function into the identical two backend methods.
3. Investigation showed the finding's framing was slightly off: it assumed the token was validated server-side, but the endpoint had no server-side auth check at all, so the query token was not even read. The real gap was the sibling's "missing authorization"; the token-in-URL concern is a secondary design constraint on that fix, not an independent bug.
4. The sibling's knowledge note already specifies the fix (read a short-lived token from the query string for these routes, since an image tag cannot send a header). That is precisely the mitigation the duplicate asks for, so net-new content is close to zero: the reverse partial-overlap pitfall, where closing as duplicate applies.
5. Mechanical wrinkle: JengoWork blocks agents from setting the obsolete/closed lanes (human-only, like done). A duplicate against not-yet-shipped sibling work cannot be closed by an agent, and the "already shipped, use testing" shortcut needs the fix to be live. Resolution used: write the audit-style description (naming the sibling as the resolving vehicle), post a decision proposal comment (close now / hold until the sibling ships then close / keep as a review checklist item; recommended: hold), move to needs input, and cross-post a note on the sibling so its implementer knows the short-lived-token requirement closes a second ticket too.

## Key Concepts

- A single automated scan can file several tickets against the same code from different angles (missing auth versus leak vector of the token itself) on the same day. Check whether a finding's file and line match another same-batch ticket before assuming every item is independent scope.

## Actionable Takeaways

- Before drafting a full spec for a scan finding, check whether a same-day sibling already covers the identical code at broader scope; the batch's own knowledge notes are the fastest way to find this.
- When the resolving sibling is not yet shipped, do not use testing and do not attempt obsolete/closed: write the audit and decision proposal, route to needs input, and cross-link both tickets so the resolution survives whichever is worked first.
