---
title: A self-disclosed deviation that claims same effect may cover only part of the acceptance line
type: lesson
tags: [engineering, review, process]
---

# A self-disclosed deviation that claims same effect may cover only part of the acceptance line

An implementer said plainly that it used database storage instead of a file and folder hierarchy: "same effect, simpler". The acceptance line was a conjunction of three independently checkable clauses: upload files, organise them into named folders, delete them via admin. The substitution satisfied upload and delete, but folder organisation was silently dropped.

Honest disclosure does not make the equivalence claim true. A reviewer who reads the comment as candour rather than as a claim will approve the dropped clause along with the delivered ones.

Rule: split a multi-part acceptance line into its separate clauses and verify each against the shipped behavior, especially when the implementer declares a substitution.
