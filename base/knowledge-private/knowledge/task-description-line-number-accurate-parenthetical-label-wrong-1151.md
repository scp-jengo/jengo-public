---
title: Task description's cited line number was accurate; its parenthetical function label was not
source: JengoWork task 1151 (coachingplatform, board 8)
type: pattern
date_integrated: 2026-09-01
tags: [task-description-verification, clickup, jengowork, coachingplatform, kennisbank]
relevance_to_jengo: prevents editing the wrong function when a task's own citation is internally inconsistent
---

# Task description's line number was right; its function-name label was wrong

## Core Claim

When a task lists several `file.cs regel ~N` citations plus a parenthetical human-readable
label ("(functie bij POST .../coach-chat)"), the two parts can be independently wrong. On
task 1151, four of five citations matched exactly (grep for the flagged pattern landed on
the exact same line number the task quoted), which built justified confidence in the fifth —
but that fifth citation's line number (`PlanStapEndpoints.cs` regel ~113) pointed at a
different function (`.../teksten/{index}/genereer`, a script-generation endpoint that DID
call the flagged old pattern) than its own parenthetical label named (`.../coach-chat`, a
separate endpoint ~80 lines later that had never called the flagged pattern at all — it had
no kennisbank grounding of any kind, old or new).

## Key Relations

- A mechanically-derived citation (line number, likely from a grep/search when the task was
  authored) is more trustworthy than a human-attached descriptive label on the same line,
  when the two disagree.
- The Done-when criterion itself ("replace KennisbankTekst() with retrieval.Zoek()") only
  makes sense against a function that currently calls the flagged old method — a function
  with zero grounding of any kind isn't a "still uses the old flat concatenation" case, even
  if its route name superficially matches the task's own wording (both endpoints are
  loosely "coach chat"-shaped).

## Implications for Jengo

Before editing based on a task's file:line citation, actually read that exact line and
line-anchor it against the same pattern the OTHER citations in the same list use. If 4/5
citations line up exactly and the 5th's line number lands on a genuinely matching pattern
occurrence while its prose label describes a different, nearby function, trust the line
number — but say so explicitly in the PR/ClickUp comment rather than silently picking one
interpretation, since a human should get the chance to say "no, I actually meant the other
one."

## Actionable Takeaways

- Verify each citation in a list independently (don't extrapolate confidence from the other
  4 to the 5th) — but DO use the other citations' accuracy as a prior when the 5th conflicts
  with itself.
- When line number and prose label disagree, the Done-when's own acceptance criterion (what
  the code is supposed to currently do wrong) is the tiebreaker: pick whichever function
  actually exhibits the described defect.
- Flag the discrepancy plainly in the PR body/ClickUp comment so a human can correct course
  in one read, rather than silently resolving it and hoping the interpretation was right.
