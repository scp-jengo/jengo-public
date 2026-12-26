---
title: "Task 1442 asked to be decomposed into sub-tasks, not refined in place — and the TaskManager/IAM building blocks for onboarding already exist"
source: JengoWork task 1442 (backlog refinement, 2026-09-04, board 3)
type: pattern
date_integrated: 2026-09-04
tags: [clickup-refinement, taskmanager, iam, iam-system-base, onboarding, access-control, epic-decomposition]
relevance_to_jengo: TaskManager/IAM onboarding is Jengo's own team-provisioning substrate; a future ticket on either repo touching users/invites/board-access should start from this map instead of re-discovering it
---

# Task 1442: decompose-and-refine-children is a distinct refinement shape, and TaskManager/IAM already has most of the onboarding plumbing

## Core Claims

1. **Some backlog tickets explicitly ask for decomposition, not in-place refinement.** Task 1442's own body ended with "make tasks for this and refine them and put them in refined, then when these tasks are made move this task to review" — an explicit meta-instruction overriding the skill's default single-task Output Contract (status=`refined`). The correct reading: treat the parent as an epic-intake ticket, create N well-scoped child tickets (each independently taken through the normal Problem/Solution/Done-when/Technical-notes template and its own Value/Effort/intent_confidence), then move the PARENT to whatever terminal status its own text names (`review` here) rather than `refined`. The parent's original description was left untouched (it's the human record of the ask); a single consolidating comment named all 4 child task IDs plus what was found already built vs. actually new.

2. **TaskManager's user/board model is fully federated to an external IAM — there is no local password/invite/email-verification concept in this repo at all**, by design:
   - `User` entity (`TaskManager.Api/Models/Entities.cs:4-23`) has no password field. Rows are auto-upserted on every OIDC login keyed by `sub` (`Program.cs:488-533`) — there is no "create user" or "invite user" endpoint in TaskManager itself.
   - `grep -ri "password"` across `TaskManager.Api` → zero hits. `grep -ri "verif.*email|invite"` → zero hits outside the unrelated task-verify-gate feature.
   - Auth is OIDC against `<dev-host>` (the internal IAM), `SaveTokens=false` (`Program.cs:76`) — TaskManager's backend does NOT retain the logged-in admin's IAM access token, so it cannot forward it to call IAM's admin API on the admin's behalf; any TaskManager→IAM server-to-server call needs its own credential.

3. **Board-level access control already shipped in full** (task 44, see [[taskmanager-boards-have-zero-access-control-model]] for the original gap + its resolution) — `BoardAccess` join table, `GET/POST/DELETE /api/boards/{id}/access` (`BoardsController.cs:173-209`, blocks removing a board's last remaining grant), `GET /api/users`, and an existing frontend modal (`frontend/src/BoardAccess.tsx`) that already does per-board grant/revoke. What's missing is a single cross-board *page* (not modal) and a way to pre-stage access for an email that has no TaskManager user row yet (which only gets created on first login — same structural gap [[iam-new-user-account-creation-is-invitation-not-userscontroller-894]] already documented for a real named person).

4. **IAM (`C:\projects\iam-system-base`, not the ambient `C:\projects\iam-system` clone) already has real invitation + email-verification + admin-password-set capability**, contrary to what a title-only read of the feature ask would suggest is missing:
   - `POST /api/invitations` (`InvitationsController.cs:33-76`, role-gated SuperAdmin/BuildingOwner/BuildingManager) — creates an invite, sends a real email (`IAM.Infrastructure/Services/EmailService.cs` + `InvitationService.cs` are real, not stubs — confirmed via `grep -rln IEmailService` hitting real `.cs` sources, not just compiled DLLs), self-accept sets the person's own password.
   - `POST /api/users/{id}/change-password` (`UsersController.cs:423-452`, SuperAdmin-only) — an admin can already set ANY EXISTING user's password directly (bcrypt, 8-char minimum). The one real gap: there is no endpoint to create a BRAND-NEW user with an admin-chosen password in one step without going through the email-invite/self-accept path first — `change-password` needs an existing user id, and invitation-accept requires the person to click the email. That gap became its own child task (#1495).
   - `IAM.API/Controllers/ServiceAccountsController.cs` + `IAM.Core/Entities/ServiceAccount.cs` — IAM already has a machine-to-machine service-account mechanism, which is the natural answer to point 2's "TaskManager needs its own credential to call IAM" gap. This is genuine prior art, not a from-scratch integration decision, and de-risked treating it as a normal Technical-notes citation rather than escalating to `needs input`.

## Key Concepts
- **"Onboarding feels missing" tickets on a federated-auth internal tool are usually a *connective-tissue* gap, not a from-scratch feature** — same shape as `refinement-feature-already-built-narrow-to-connective-tissue-gap.md`, just spanning two repos (TaskManager + IAM) instead of one. Check both repos' actual controllers before assuming nothing exists; a title like "onboarding new users should be easy" reads like zero infrastructure exists, but here ~70% of the mechanism (board access, invite+verify, admin password-set-for-existing-user) was already live.
- **Epic-decomposition tickets need their own Value/Effort/intent_confidence per child**, not one shared estimate for the parent — the parent here got its own intent_confidence (72%) scoped to "did the decomposition capture the ask correctly," separate from each child's own confidence in its individual spec.

## Key Relations
- Extends [[taskmanager-boards-have-zero-access-control-model]] (board access is now further along than that doc's original "just shipped, needs backfill" state — it's the reusable substrate for a whole feature, not just closed) and [[iam-new-user-account-creation-is-invitation-not-userscontroller-894]] (this ticket needed the same IAM controllers that doc mapped for a single named person, generalized into a feature spec).
- Sibling pattern to `refinement-feature-already-built-narrow-to-connective-tissue-gap.md` (Trip Planner) — same "ticket undersells what already exists" shape, cross-repo instead of single-repo.

## Implications for Jengo
- Any future TaskManager ticket touching "users," "invite," "password," or "board access" should start from this doc's endpoint map instead of re-deriving it via a fresh Explore sweep of both repos.
- Any future backlog ticket ending in an explicit "make tasks for this / refine them / then move [status]" instruction should be read as an epic-decomposition request, not a signal to force the single-task Output Contract onto one bloated description.

## Actionable Takeaways
- Child tasks created: #1493 (Manage Users & Board Access admin page, TaskManager), #1494 (stage board access by email before first login, TaskManager), #1495 (IAM admin-create-user-with-password endpoint, iam-system-base), #1496 (one-button Add Team Member flow tying 1493+1494+1495 together, blocked on all three).
- Next TaskManager/IAM refinement: check `GET /api/users` + `GET /api/boards/{id}/access` (both readable with a plain agent API key, no elevated role) before assuming a person/board-access state needs investigation from source.
