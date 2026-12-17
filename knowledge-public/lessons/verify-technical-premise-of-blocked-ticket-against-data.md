---
title: Verify the technical premise of a "needs a human decision" ticket against the real data
type: lesson
tags: [engineering, review, process]
---

# Verify the technical premise of a "needs a human decision" ticket against the real data

A deck-builder ticket had been parked as "needs a decision" because, it said, only 54 of 251 cards had a faction assigned and the rest could not be trusted by naming. A human then answered the design question in a comment. Before re-specifying from that answer, a five-line script loaded the actual data file and counted, per faction, membership across the deck lists and option lists. In fact 235 of 251 cards were already assigned, fully typed end to end, and the ticket's own named counter-examples were all present. The remaining work was a small frontend filter, not a large data-population pass.

A ticket's explanation of why it needs a human is a claim by whoever wrote it, and it can be wrong about what data exists. If a human later answers the design question the false premise implied, a second session that accepts the same premise will re-spec around it.

Before rewriting a spec from a human reply, re-check the "X does not exist in the data" claims by inspecting the data itself.
