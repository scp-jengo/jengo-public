---
title: A sales/demo tenant's seed data can be modeled on a real, identifiable person — check for likeness before it goes live
source: JengoWork task 392 (coachingplatform/Coach OS, board 8), PR #51
type: pattern
date_integrated: 2026-09-05
tags: [pii, likeness, demo-data, seed-data, coachingplatform, review-checklist]
relevance_to_jengo: a public-facing sales demo built from realistic-looking seed content is a place a real person's biography can leak in unnoticed, and it recurs across any project with a "demo tenant"/"showcase" concept
---

# Demo tenant seed data modeled on a real identifiable person

## Core Claims

1. **Realistic-sounding demo/seed content is not automatically fictional.** a coaching platform's
   demo tenant (seed methods and a tenant settings file) read as generic showcase content on the surface, but
   carried three concrete real-identity markers once actually audited: a real surname,
   a specific biography detail (a career background expressed through a
   participant's dossier/chat rather than the coach record itself), and a named real
   co-presenter for one listed lecture. None of these were
   flagged by any prior build/test/review pass — the content built and ran fine as pure seed data.
2. **The biography detail didn't live on the coach's own record.** It was encoded through a
   demo *participant*'s dossier fields and an associated chat transcript —
   a device to make the coach's own story land by showing someone whose journey mirrors it. A
   review that only greps the coach's own `Gebruiker`/`instellingen.json` fields for real-name
   detail can miss this; the biography leak can be one hop away, on a supporting demo record.
3. **the owner independently flagged the exact same issue same-day**, before the refinement session
   that produced task 392 had finished writing it up — "kun je de edino-demo in een generieke
   motivational coach demo veranderen" landed as a comment on the task mid-refinement. This
   confirms the class of finding is real (not an over-cautious agent read) and that it's worth an
   explicit check on OTHER projects' demo/showcase tenants, not just this one.
4. **The correct resolution reconciled two different instructions rather than picking one**: the
   original brief said "keep the first name only" (an intentional partial-genericization
   decision made earlier), while the owner's later comment asked for a "fully generic" demo. Read
   literally these look contradictory; the resolution kept the first name (satisfies the original
   brief) but stripped every OTHER real-identity marker (satisfies "generic") — surname, bio
   detail, and co-presenter name all replaced with invented content, while an actually-invented
   full name was deliberately avoided for the co-presenter slot (a solo lecture was substituted
   instead) specifically to not risk introducing a NEW accidental collision with a different real
   person's name.

## Key Concepts

- **Likeness risk vs. plain content quality.** This is not a "the copy is generic/bland" review
  question — it's the same category of risk as PII in public content (see `CLAUDE.md`'s "Public
  Content Security" checklist), just for a person's *identity/biography* rather than raw PII
  fields. A demo persona doesn't need an email address or phone number to be a genuine likeness
  problem; a distinctive enough surname + biography + named associate is already identifying.
- **One-hop leakage.** The real-identity detail need not live on the "obvious" record (the
  coach/persona itself) — it can be encoded on an adjacent demo record (a participant, a listed
  event, a co-presenter field) built to make the persona's story land emotionally.

## Implications for Jengo

- When a task's own description already names the specific real-identity markers to strip (as
  task 392's did), that description is a checklist, not just a problem statement — grep the WHOLE
  repo for each named marker (not just the file the task's own "technical notes" points at) before
  declaring the de-identification complete. On task 392 this caught the same surname baked into
  THREE separate files the task's technical notes didn't mention: `Program.cs`'s `Tenant.Naam`
  seed line, and a `placeholder="..."` example string in `Admin.tsx`'s "create new tenant" form.
- Other demo personas in the same seed file were not audited as part of this task; they are built the same way (a named
  demo coach + trainings + participant records) and are worth the same likeness check proactively if a refinement pass touches them.
- More generally: any project with a "demo tenant"/"showcase persona"/"sample customer" concept
  (not just coachingplatform) is worth this same check whenever its seed data is edited or a task
  explicitly touches it — the risk class is generic, only the specific repo/file names differ.

## Connections to Existing Knowledge

- `CLAUDE.md` → "Public Content Security" checklist (PII scan before publishing) — same underlying
  concern (a real person's identifying information reaching a public-facing surface), extended
  here from raw PII fields to biographical likeness in seed/demo content.
- `coachingplatform-edino-demo-genericize-392-refined.md` (session memory) — the refinement-stage
  note for this same task; this knowledge doc is the implementation-stage follow-through.
  `Seed.cs`/`TenantInitService` territory; unrelated failure mode (schema/tracked-file drift, not
  content likeness) but useful adjacent context for anyone touching this tenant's seed data next.

## Actionable Takeaways

- When a task names specific real-identity markers to remove, grep the ENTIRE repo for each marker
  literally (surname, distinctive biography phrase, named associate) before considering the
  de-identification done — don't trust the task's own file-list to be exhaustive.
- Check adjacent/supporting demo records (participants, co-presenters, sample events), not just the
  "headline" persona record — the identifying detail is often encoded one hop away, where it does
  the emotional work of making the persona's story land.
- When inventing a replacement for a removed real name (e.g. a co-presenter), consider whether the
  slot can be dropped or genericized entirely instead of substituting a freshly-invented full name
  — a made-up name still carries a small risk of coincidentally matching a real person; removing
  the "named individual" framing altogether (e.g. a solo event instead of a duo) sidesteps that
  risk completely when the task's intent allows it.
