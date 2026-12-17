---
title: Two just-merged sibling PRs can already cover most of a task's scope
type: lesson
tags: [engineering, review, process]
---

# Two just-merged sibling PRs can already cover most of a task's scope

A task asked for a photo-based bird-spotting game (capture, AI species identification, guess-before-reveal, scoring). Its comment history said "picking this up now that sibling tasks X and Y have merged". Reading those PRs' actual diffs showed one sibling, under a generic "games backend" module name, already implemented photo upload, EXIF stripping, sharpness scoring, vision-model identification, per-photo scoring and a bird game definition; the other added the location trigger framework. The real remaining work was glue.

Do not assume merged siblings only unblocked prerequisites. Read their diffs, which may contain the domain logic under a name that does not match the task title, before estimating or implementing. Otherwise you re-implement most of a feature from scratch.
