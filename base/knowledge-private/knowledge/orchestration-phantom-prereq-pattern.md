---
id: orchestration-phantom-prereq-pattern
tags: [clickup, orchestration]
domain: orchestration
---
# Orchestration phantom-prereq pattern — "Third X impl" without prior infra

**Date observed:** 2026-05-10
**Concrete instance:** ClickUp 869d7xu26 — "Step 13 — Newsletter publisher (Mailchimp or self-hosted)"
**Repo:** owner/seo-god (pSEO Velocity Integration, umbrella 869d7x2fn)

## The pattern

Orchestrator-generated task descriptions sometimes presuppose infrastructure that
hasn't shipped. The 869d7xu26 description opens with:

> Scope: Third `IChannelPublisher` impl; per-website subscriber list;
> campaign-create-and-send.

Greppable reality on `origin/develop`:

```
$ grep -r "IChannelPublisher\|ChannelPublisher\|DistributionChannel" backend/
(no matches)
```

There were no prior `IChannelPublisher` impls. None of the open Wave-E PRs
(#484, #482, #486) introduced one either. The "Third" framing is aspirational —
it was written assuming earlier steps would land first, but the umbrella plan
also has Step-numbering drift (plan §11 says Step 14 owns DistributionChannels;
the actual Step-14 PR shipped PhaseService instead).

## The trap

Two failure modes:

1. **Refuse to act ("blocked on prereqs").** Posts a needs-input comment, the
   orchestrator re-fires the task, the queue stalls. The protocol's
   "needs-input loop short-circuit" exists because this happens repeatedly.

2. **Implement only the leaf and stub the abstraction.** Creates a
   `MailchimpNewsletterPublisher` that hard-codes its own DI registration with
   no interface. Future channel adapters can't slot in. Drift compounds.

## The right move

**Seed the abstraction inside the leaf PR, behind a registry.**

For Step 13 this meant: ship `IChannelPublisher`, `ChannelPublisherRegistry`,
`DistributionChannel` model + EF migration, *and* the Mailchimp adapter, in one
~16-file PR. The next channel adapter (Reddit/X/LinkedIn) registers itself
against the existing registry without breaking the controller, the DTO shape,
or the DB schema.

Three constraints that made this safe rather than scope-creep:

- The interface is small (PublishAsync + TestSendAsync return structured
  records — no exceptions on vendor errors).
- The DB schema is generic (single `ConfigJson` TEXT column carries
  vendor-specific config so no new migrations per channel).
- The vendor enum is open (`NewsletterVendor.Listmonk` reserved but disabled in
  UI; second adapter is additive, not a refactor).

If those three didn't hold, "seed the abstraction now" would be premature —
better to push back on the orchestrator and ask which prior step is missing.

## Diagnostic check before applying this pattern

Before seeding the abstraction, verify:

```
gh pr list --repo <repo> --state open --json number,headRefName,title \
  | grep -i "<topic>"
```

If a sister PR is already mid-flight introducing the same abstraction → push
to that branch instead. If genuinely none exist (my case — closest hit was
#484 which renamed itself to PhaseService) → seed it.

## Related: base-branch debt as confirmation signal

After my files were in place, `dotnet build` failed with 15 NU1201 errors
(Hazina projects target net10.0, seo-god is net9.0). I rebuilt
`origin/develop` with zero diff and got the same 15 errors, confirming this
is base-branch debt that affects every sister PR equally. The orchestration
protocol explicitly carves out this case ("if it is base-branch debt that
affects sister PRs equally, do NOT silent-exit"). The diff between "my fault"
and "inherited" is one extra build against the unmodified base — cheap and
worth doing every time.

## Why this is hard to spot from the description alone

The umbrella plan reads coherent end-to-end. The ClickUp task descriptions
read coherent in isolation. The drift only shows up when you cross-reference
plan §7.7 (says "first adapter is RedditChannelAdapter") with the actual
Step-14 PR (PhaseService) and Step-13 description ("Third"). The lesson:
spend the first 5 minutes greping for the abstraction the task assumes
exists. If it isn't there, the task is the first impl, not the third.
