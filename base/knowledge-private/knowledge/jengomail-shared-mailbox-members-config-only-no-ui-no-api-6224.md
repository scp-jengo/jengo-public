# JengoMail shared mailbox: members are config-only (no UI, no API) - task 6224

Date: 2026-10-21. Board 3 (Jengo Work), task 6224 "Decide how the team shares info@a client project.com", prioritize lane, scored V5/E3/U3/IC70, landed in `schedule backlog`.

## What was found

- JengoMail (<github-org>/jengomail, origin/develop 964e9d5) lets several logins use one mail account through the `MailAccountMembers` table (task 3270, PR #24). Access check = owner OR member (`OwnershipExtensions.Accessible*`).
- There is NO controller endpoint and NO frontend screen that adds or removes a member. Greps for `members` / `MemberEmail` outside the seeder, ownership extensions, entity, db context and Program.cs DDL return nothing.
- The only two ways in: (1) config `Ownership:Members:{mailbox address}` = comma list, read by `OwnershipSeeder.Seed` at every start-up and applied add-only (it never removes a row); (2) a direct INSERT into `MailAccountMembers (AccountId, MemberEmail)`. Config goes in `appsettings.Local.json` (optional file, `reloadOnChange`, but the seeder runs only at start-up, so a restart is needed).
- So "add team members through MailAccountMembers" (as the ticket puts it) is a live-host edit plus restart on the production host, not a click. Removing a person = delete the row by hand; removing the config line alone does nothing.

## Meeting source

Meeting Q55ZGI (20 Oct 2026) 16:15:17, the owner: "I need to link this to my, my info at Martin de Jong email address as well, because then you guys can also. [16:15:33] So use it." Read next to account 21 (info@a client project.com) already having OwnerEmail user@example.com, the most natural reading is the JengoMail-members option, not a DirectAdmin forwarder. He did not name an option or any team member, so the decision stayed with him.

## Reuse

- Effort for any "give person X access to shared mailbox Y in JengoMail" ticket: one config line + restart + test mail (E3 incl. verification), plus an ops go-ahead because it touches the live host.
- Before promising a UI path for sharing a mailbox, grep the controllers and `frontend/` first.
- Related: account 21 stuck sync (task 6223), delivery failure fix (task 6082), JengoMail 6201 notes in the memory index `jengomail-index`.
