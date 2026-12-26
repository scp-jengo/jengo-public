# Course Session 2 "Win+R -> jengo": what the Run dialog actually resolves, and where the course text lives (task 5919)

Task 5919 (JengoWork board 89, Jengo Listings / a client project course "AI Software Lifecycle"), refined 2026-10-19, intent_confidence 70.

## Core claims

1. **The task text's mechanism was wrong.** It said: put a shortcut named "jengo" in the Windows Startup or `shell:sendto` folder (or add the workspace to PATH). Startup runs the item at every login; SendTo is a right-click menu. Neither feeds Win+R. The meeting transcript (IJ8QZX) only has "Windows key plus R, type Jengo, Enter, Jengo starts" - the actual setup was on the owner's shared screen, so the transcript cannot confirm any mechanism.
2. **Tested (ShellExecute with a working dir, which is what the Run dialog calls; Run starts in the user profile folder):**
   - `jengo.lnk` (shortcut to a start.bat) in the working dir: WORKS
   - `jengo.bat` wrapper in the working dir: WORKS
   - `jengo.lnk` in a folder on PATH: WORKS
   - workspace folder on PATH holding `jengo.bat`: WORKS
   - `jengo.lnk` only in a Startup-type folder: NOT FOUND
   A bare `start.bat` cannot just be copied into the user folder: it does `cd /d "%~dp0"`. A shortcut keeps the target, so a `.lnk` named `jengo` in `C:\Users\<name>` is the zero-admin, zero-PATH recipe. Not tested: the Run dialog itself (cannot be driven headless) - the spec keeps one manual real-Windows check.
3. **Course text is live-only.** The a client project course is ONE record: `content_html` (~28 KB, all 9 sessions) in `scraper/data/courses.json`. The live copy is `C:\deployed\jengo-listings\scraper\data\courses.json` on the test server (<server-ip>); git `develop` has no Quick Start / Bootstrap prompt / start.bat text at all. `scripts/build_course_content.py` rebuilds `content_html` from `scraper/data/ai-software-lifecycle.md` (an older, shorter overview) - running it would wipe the live sessions. Deploy path: `deploy_courses.py` -> load_static courses. The page template (`.dl-btn`, sidebar, page nav) is also live-only (see tasks 5910/5911).
4. Session 2 page has OS tabs (`data-os` windows / mac / linux) and per-agent tabs (Claude Code, Codex, OpenCode, Cursor, Windsurf); the start.bat is created by the agent from the "Bootstrap prompt" step. A Win+R step belongs in the Windows block only.

## Trap that bit this session (cost: a stray hidden Jengo launch)

`Process.Start("jengo")` with UseShellExecute in a scratch dir that had NO jengo file did not fail - it resolved to the real `<jengo-root>\jengo-system-owner\jengo.bat` on this dev server's PATH and started a hidden Jengo launcher (cmd -> session-tracker.ps1 -> children). Killed by PID (`taskkill /PID <cmd pid> /T /F` on that one tree; the orchestration chain `jengo-system-private\jengo.bat --orchestration` is a different tree - never kill by name). **Rule: when testing bare-name resolution on this host, use a name that cannot exist on PATH (e.g. `zz5919probe`), never `jengo`.** For "not found" negative controls use a non-colliding name too.

## Implications for Jengo

- Any course/instruction step that says "type jengo in Win+R" on a student machine is fine (no `jengo` on their PATH); on this dev server it collides.
- Several backlog course tasks edit the same `content_html` blob (5926 git init in Session 2, 5918 slugs, 5912 step-skip, 5911 starter kit/file name, 5842-5845, 5922, 5924): sync the live JSON into git ONCE first, otherwise each PR overwrites the others on deploy.

## Connections

- `jengo-listings-5724-a client project-source-site-vs-live-collections-gap-map-quotes-tools-courses-members.md` (same live-vs-git drift family)
- `jengo-listings-5922-course-content-lives-only-on-server-not-git-coachos-not-source-deploy-reverts-live-course.md` (same finding from the sessions 5-9 task, written the same day: deploy from develop reverts the live course)
- `jengo-5722-course-to-skill-concept-wiki-half-already-covered-3080-5044-4474-decision-abc-needs-input.md`
- Siblings: 5910 (button colour, live template not in git), 5911 (Starter Kit ZIP; jengo.bat vs start.bat naming), 5926 (git init before first `claude`).

## Actionable takeaways

1. Spec for 5919 = optional Windows-only step: shortcut named `jengo` -> start.bat in the user folder, plus an agent prompt that creates it. Do not mention Startup/SendTo.
2. First implementer of any course task: copy the deployed courses.json (and learn template) into git, then edit.
3. Negative controls in shell-resolution tests need a non-colliding name.
