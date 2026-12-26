---
title: JengoMail spam filter (task 4954) - the info@ flood is "domain-authentic" brand-impersonation spam that SPF/DKIM/DMARC cannot catch; an explainable score calibrated on the real inbox does
source: JengoWork task 4954 (TODO dispatch), <github-org>/jengomail PR #65, verified 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengomail, spam, dmarc, heuristics, calibration, explainability, imap, windows-tooling]
relevance_to_jengo: any future spam / phishing / triage work on a mailbox Jengo reads (JengoMail, Lango, the info@ inbox itself), and the general method of tuning a classifier on live data through the MCP read tools before writing it
---

# Core claims

1. **The flood is not forged mail.** the owner's user@example.com inbox (2026-10-05: 117 INBOX messages, ~90 unread) was almost all Dutch scam/promo mail with a *fake brand as the display name* ("Albert Heijn", "ANWB / De Wegenwacht", "Zilveren Kruis", "Intrum Incasso", "SumUp", "OpenAI") sent from **random-letter local parts on unrelated foreign domains** (`[email removed]`, `*.edu.mx`, `*.ac.id`, `*.gov.ph`, `rotarypublicschool.org`) - compromised school/government mailboxes and throwaway domains. Each of those domains is authentic for itself, so SPF/DKIM/DMARC pass or are irrelevant. The existing inbound-DMARC guard (task 3611, [[email-security-dmarc-enforcement-gap]]) catches only "forged exact domain" (a fake user@example.com) and could not have helped here.
2. **What does separate spam from real mail** (measured on ~120 real messages): display-name brand vs. sender domain mismatch (alone enough), mixed-case random local part, numeric local part, institution-relay TLD structure (`edu|ac|gov|go|sch` + country), Dutch text from a non-.nl/.be domain, unfilled template fields (`[email]`, `{naam}`, `[first_name|reiziger]`), known scam phrases, and **repetition**: the same subject from several different domains (campaign) and domains/subjects already present in the account's own Spam folder. Lure words ("gratis", "claim", "enquete") are individually common in legitimate newsletters, so they are capped and can never cross the threshold alone.
3. **Real mail scored 0** in the calibration set: recruiter and HR mails, vendor sign-in links (local parts with digits and dashes - the random-letters test deliberately requires letters-only), 2FA mails, shop and parcel notifications, hosting mails, security alerts, newsletters. Spam scored 65-100. Borderline Dutch marketing from .com domains ("Warmtepomp Advies NL") scores 45 alone and is caught when the campaign repeats - accepted, with a one-click scan to retro-clean the INBOX.
4. **Explainable beats clever here.** The score returns reason codes (translated in the UI). A wrongly moved message is then understandable, and "Not spam" adds an allow entry. A black-box LLM verdict per message would cost tokens on every message and could not say why; it is filed as phase 2 (task 4960), for the grey band only.

# Design that proved useful

- Never-spam gate before any scoring: own domain (system mail arrives as user@example.com), allow list, addresses the user wrote to (Sent). Then discount for domains the user *keeps* mail from in his own folders. Starred messages are never moved; nothing is ever deleted.
- Context (allow/block, Sent recipients, spam-folder domains/subjects, subject->sender-domain sets) is built from the cached mailbox and cached 10 minutes per account, invalidated on list changes.
- Same hook rules as the DMARC guard: INBOX only, new messages of a delta sync only, **never during the first backfill** (a fresh account would otherwise lose its history), best-effort (never break the sync).
- Folder choice trap: this account has both a top-level `Spam` and a nested `INBOX.spam` (own system mail routed there by a server rule). Match top-level known names before nested ones, otherwise whichever comes first in the list wins.
- Domain rules for shared providers (gmail.com, outlook.com, ziggo.nl ...) are refused: one click would otherwise block or allow thousands of strangers.
- Seeding: info@ is set to policy `move` once at startup, only while the policy is NULL; a user's explicit `off` is stored as `'off'` so the seed never overrides it.

# Method worth reusing: calibrate on the live inbox before writing the rules

The JengoMail MCP read tools (`list_accounts`, `list_folders`, `search_messages`) gave the real INBOX/Spam/INBOX.spam contents in three calls. The real messages became the test fixtures (`SpamScorerTests`: 10 real spam + 9 real legit rows as `[Theory]` data), and a throw-away calibration test printed score + reasons for 28 ambiguous messages; that run exposed two weak spots (Dutch detection too strict, no signal for Dutch marketing from .com) before any UI existed. Delete the scratch test afterwards.

# Operational gotchas hit in this session

- **A PowerShell tool call with a bash heredoc (`python - <<'EOF'`) is a parse error and runs NOTHING** - including the `Stop-Process` line written before it. The API server I meant to stop kept running and held the SQLite file. Keep PowerShell calls pure PowerShell and run Python through the Bash tool; after any failed call re-check what is still running (`tasklist //FI "PID eq N"`).
- **Python text-mode `open(p,'w')` on Windows writes CRLF** into LF files: whole-file diffs on 6 files. This is already documented ([[python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff]], [[python-write-text-mode-crlf-silent-diff-explosion-4150]]) and recurred anyway - the check that caught it was `git diff --stat` right after the first scripted edit. Use `newline=''` on both read and write (helper kept in `C:/temp/edit4954.py` pattern), and always look at the diff stat before running tests.
- `todo -> review` is rejected on board 37 ("transition ... not in the allowed transitions"); `todo -> busy -> review` works, score PUT rides on the `review` PUT ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).
- Verifying a schema change on a real file: boot the app once on a temp `Data:Dir`, `DROP COLUMN`/`DROP TABLE` the new objects with sqlite3 to simulate the old production DB, boot again and assert the self-heal ran; dev login (`Auth:DevUser`) mints the cookie as `<DevUser>@localhost`, so set account `OwnerEmail` to that.

# Connections

[[email-security-dmarc-enforcement-gap]] (the DMARC side), [[jengomail-inboundauth-write-only-sender-details-4483]] (sender-auth panel), [[jengomail-mailbox-processor-proposal-cap-empty-tools-pattern-1733]] (AI mailbox processing, where phase-2 AI classification would hook in), [[jengomail-rules-engine-no-age-condition-sweep-disabled-by-default-3234]] (rules run only on manual /run or an opt-in sweep, which is why a sync-time hook was needed).

# Actionable takeaways

- For "my inbox is full of spam" tasks: sample the real inbox first; check whether the senders are forged (DMARC) or merely authentic-but-bad (display-name brand mismatch, random local parts, relay domains) before choosing a mechanism.
- Ship a dry-run + reasons before any bulk move, and make the first backfill a no-op.
- After deploy (needs the owner's go): Edit account -> Spam filter -> "Check inbox now" -> "Move N to Spam" clears the existing backlog.
