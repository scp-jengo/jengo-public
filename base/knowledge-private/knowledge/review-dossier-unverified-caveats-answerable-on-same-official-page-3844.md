# Reviewing a research/subsidy dossier: the "not verified" caveats are often answerable on the page already cited

**Confirmed 2026-09-24, JengoWork task 3844 (Debat Thermometer pilot-dossier, board 73, no PR: deliverable was a knowledge-private commit).**

## What happened
The implementer fetched the official SvdJ regulation page and wrote a careful, honest subsidy concept, with an explicit "Niet gecontroleerd" list. Re-fetching the SAME page in review showed that the caveats and a few confident statements were both off, in opposite directions:

| Concept said | Official page says |
|---|---|
| "Voorgesprek verplicht" (pre-meeting mandatory) | "adviseren we om eerst contact met ons op te nemen": advised, not mandatory (overstated) |
| "Next application period not published, ask the coordinator" | Three periods listed with a EUR 150.000 ceiling each: 1 Sep-9 Nov 2026, 1 Apr-9 Jun 2027, 1 Sep-9 Nov 2027 (understated; changes the go/no-go urgency) |
| "Unverified which cost types are subsidiable" | A "Subsidiabele kosten" section lists them (hours, coordination, journalistic titles, travel, inhuur/inkoop of tools or support "voor zover noodzakelijk") |

Everything decision-critical the concept stated (deadline 9 Nov 2026 23:59, EUR 25-75k, research-institution-only applicant, minimum two titles, 6-12 months, RPO innovation scheme repealed 1 Apr 2024 on wetten.overheid.nl) was correct.

## Pattern
1. In a dossier built on official sources, every line marked unverified is a cheap review target: re-fetch the primary source and search for the exact term before accepting the caveat.
2. Also diff the *modality* of each rule (advised/mandatory, may/must, from/until) against the source; a one-word shift ("adviseren" -> "verplicht") is easy to write and invisible to a reader.
3. A "date not published" claim deserves a search for the sibling periods on the same page: the deadline structure (how many rounds, per-round ceiling) decides whether "decide by X or lose the chance" is true.
4. Fetch via curl with a browser UA and strip tags; the page came back as 171 KB of HTML in one call (no WebFetch needed).

## Related
- Figures in the sales one-pager were checked against the live JSON in `C:\deployed\debate-thermometer\data\reports\<id>.nl.json` (`meta.view_count`, `gesprek.temperature.score`, `debat.temperature.score`, `draagvlak.*.score`, `engagement.comments_per_1000_views`); `transcript_beschikbaar=false` is why the NOS sample shows "n.v.t." for the conversation temperature.
- Comment-gate 422 on a status PUT ({"gate":"comment","missing":["comment"]}): post the verdict comment first, then retry the PUT once; see comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147.md.
