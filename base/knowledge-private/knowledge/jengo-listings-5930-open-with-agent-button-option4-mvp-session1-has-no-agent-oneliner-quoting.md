# Jengo Listings 5930 - "Open with agent" course button: why the MVP is a copy-prompt block, and who builds it (2026-10-19)

Refinement of the meeting IJ8QZX ticket "Open this page with my coding agent". Ended `refined`, ic 74 (creation pipeline had seeded 92), V34/E8/U8/risk 20.
The ticket listed four options and named option 4 (copy a prompt) as the MVP; the spec keeps option 4 and says why 1-3 stay out.

## Why only the copy-prompt block
- Option 1 (`claude "read <url> and complete the steps"`) is Claude Code only. The course tool selector on the live `/learn/N/` pages offers
  five agents (Claude Code, Codex, OpenCode, Cursor, Windsurf); Cursor and Windsurf are IDEs with no CLI to paste a one-liner into.
  A multi-sentence prompt inside double quotes also breaks differently in cmd, PowerShell and bash. A plain prompt pasted into the agent's
  chat works for all five.
- Option 2 (`claudecode://` URI scheme): Claude Code support not confirmed from this session, so it stays an unverified follow-up.
- Option 3 (pre-filled claude.ai chat): a claude.ai chat cannot act on the student's machine, so it cannot do the steps.

## Things that are not obvious
- **Session 1 must not get the block.** Session 1 is "Installing a Coding Agent"; the student has no agent yet. Sessions 2-9 get it.
  Session 8 (phone) still gets it, but the prompt must tell the agent to name steps only the student can do.
- **Build the prompt URL from the page's own canonical address**, not a typed string: the sibling ticket to move `/learn/2/` to slug URLs
  (and the later move off test.a client project.com) then needs no change here.
- **Agents can read the course page**: `curl` and a `Claude-User` user agent get 200 from test.a client project.com, a python-requests UA gets
  403 from the WAF (same trap as [[a client project-waf-blocks-python-requests-useragent-plus-datemodified-drift]]). Hence a "if you cannot
  open the link, tell me" line in the prompt instead of silently failing.
- The live page already has `.copy-btn` on every `<pre>`, `.tool-section`/`.os-section` hiding and a `ts-btn` tool/OS selector, all injected by
  inline JS in a template that exists only on the server (no branch of <github-org>/jengo-listings contains `tool-selector`, `ts-btn` or `copy-btn`).
  Reuse the copy-button behaviour; do not write a second clipboard helper.

## Course ticket cluster (board 89) - avoid four separate syncs
Four open course tickets all start from the same live-only template: the Starter Kit ZIP, "sessions 5-9 need more content" (see
[[jengo-listings-5922-course-content-lives-only-on-server-not-git-coachos-not-source-deploy-reverts-live-course]]), this one, and the
"Do it with your agent" redesign. Each lists "get the live template into git" as a Done-when item. Whichever lands first should do the sync;
the others rebase on it. Overlap rule written into this ticket: 5929 writes per-session prompt content, this ticket builds the block, whichever
lands first builds the block and the other reuses it.

Related: [[jengo-listings-5724-a client project-source-site-vs-live-collections-gap-map-quotes-tools-courses-members]].
