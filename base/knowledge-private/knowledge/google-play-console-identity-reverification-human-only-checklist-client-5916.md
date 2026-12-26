# Play Console identity re-verification is a human-only step (Maa Ride, task 5916)

**Date:** 2026-10-19 | **Board:** JengoWork 42 (Maa Ride / a client) | **Outcome:** refined as a human-action task, moved to `needs input`, intent_confidence 55, HUMAN_ONLY.

## What the ticket was
Meeting IJ8QZX (19-10): the person in a client said the console "is asking me again to upload the documents". the owner asked whether Jengo could do it. The extractor filed it as Google Play Console.

## Findings (verify before reuse)
- **The transcript is ambiguous.** The 09:35 lines mention Google Console, the 09:39 lines ("you have paid it, it is processing, waiting for confirmation... asking me again to upload documents") read like the Apple Developer step that task 5915 tracks ("may take up to 2 business days"). Ask which store before writing a spec; do not trust the extractor's store name.
- **Identity checks cannot be delegated to an agent.** Google ties verification to the account owner and their logged-in session; if verification fails, apps are removed from Play. Automating the upload through a browser risks the account and means handling ID scans. Recommended path: account holder uploads by hand, Jengo only supplies a checklist. Never attach or send ID images to a task or to Jengo.
- **Rejection causes (Google help 9198012 / 13634888):** expired ID; photocopy, screenshot or black-and-white copy of a colour ID; one side only; blurry/cropped/glare; name not exactly as on the ID; payments-profile type (individual vs organisation) differs from the developer account type; ID from a different country than the payments profile. Organisations also need a D-U-N-S number plus an authorised representative's ID.
- **Whose identity?** Another task tracks the store-account owner and account type. Before anyone uploads, confirm whose name is on the account and which team member holds it (the account holder does the face/ID check). Recovery-phone details for the account are documented elsewhere (see vault).

## Pattern
When a backlog ticket's "work" is something only the account holder can do in their own session (identity checks, KYC, 2FA, CAPTCHAs), do not refine it as agent work: write the human-readable spec with the checklist, post the one-line ask, move to `needs input`, emit `HUMAN_ONLY:`. A refined status would only send a TODO agent into the same dead end.

## Housekeeping seen in the same session
- C: had about 75 MB free at wrap-up (Get-PSDrive C); a `cut` write failed with "No space left on device". Writes of a few KB still worked. Not caused by this session.
- JengoWork: the description PUT did not auto-advance the task out of `needs input`; setting the status first (comment, then PUT status + scores) and the description afterwards kept it where it belonged. Task already had value/effort set, which is the auto-advance trigger when sent from backlog.

Related: [[a client-ride-5067-ios-capacitor-shell-pr43-adopted-wip-devicetoken-overlaps-stale-pr11-prtest-runner-auth-dead]], `jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md`.
