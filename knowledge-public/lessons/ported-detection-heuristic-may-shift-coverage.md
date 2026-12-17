---
title: A ported detection heuristic can shift coverage instead of expanding it
type: lesson
tags: [engineering, review, process]
---

# A ported detection heuristic can shift coverage instead of expanding it

A directory-name signature check (hex-named or campaign-prefixed folders) was ported from an incident-response script into a scanner plugin. The PR claimed "broader than the original, not weaker". The match function was correct and it did fire at nested depths the original never reached. But the new code's call graph only invoked it on the plugin, theme and similar directories, while the root-file scan skipped every directory entry. So a suspicious folder at the site root, or directly under the content directory, which are the two depths the original script was built and field-tested for, was never flagged.

"Broader" is a claim about the call graph, not only the regex. Verify it with a live fixture: create a throwaway tree with a suspicious folder at each depth the original covered and run the real scan entry point, instead of comparing regexes in a diff.
