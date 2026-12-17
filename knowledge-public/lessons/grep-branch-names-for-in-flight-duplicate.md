---
title: Grep branch names for the topic keyword to find an in-flight, partially overlapping duplicate
type: lesson
tags: [engineering, review, process]
---

# Grep branch names for the topic keyword to find an in-flight, partially overlapping duplicate

A request to show inbox and sent mail as one thread looked fresh: no duplicate title, no migration marker. One command, `git branch -a | grep -i thread`, showed an unmerged branch implementing about 900 lines of Message-ID based threading, already in a PR with changes requested.

A changelog grep alone is not enough, because prose can describe the same feature in different words ("conversation view" vs "threading" vs "one thread"). Branch names follow a convention (`feature/<id>-<slug>`), so they are a more reliable keyword surface and reflect live state.

The right disposition was neither "close as duplicate" (the work is not shipped) nor "ignore and rebuild" (guaranteed merge conflict). Instead: name the in-flight PR as a hard predecessor and the first acceptance item, and narrow the new ticket to the slice the other branch does not cover (here, cross-folder merging, a replied indicator, per-conversation unread counts). Run both the changelog grep and the branch-name grep.
