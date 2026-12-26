# JengoMail mobile menu dead-ends: JSX toggles `open`, CSS only knows `drawer-open` (task 6200)

**Trigger:** a new user on a phone could not add a mailbox. The "+ account" button exists (MailView.tsx, sidebar header, `icon-btn always`), but the hamburger in the mobile top bar opened a menu that never appeared.

**Root cause (verified in the LIVE bundle, no login needed):** `MailView.tsx` renders `<aside className={'sidebar' + (mobileDrawerOpen ? ' open' : '')}>` and `<div className="mobile-drawer-backdrop open">`. `App.css` (below 1024px) parks the sidebar at `translateX(-100%)` and only brings it back with `.app > .sidebar.drawer-open`; the backdrop is `display:none` and has no `.open` rule. So the state flips, the DOM class changes, and nothing is ever painted. Came in with commit 7523987 (3544 mobile drawer follow-up); the earlier redesign 8c63127 used the same pair of names.

**Cheap proof recipe (reusable for any "toggle does nothing" report on a Vite SPA):**
1. `curl` the live `index.html`, pull the hashed `index-*.js` and `index-*.css`.
2. `grep -o 'className:`sidebar`[^)]*'` in the JS to see the exact class the toggle adds.
3. `grep -o '[^}]*<class>[^}]*}'` in the CSS. Zero hits for `.open`, one hit for `.drawer-open` = mismatch. Minifiers keep class strings intact.
No browser, no OIDC login, no local build.

**Why the "desktop site" workaround failed too:** Android Chrome and iOS Safari desktop mode lay the page out at about 980 CSS px, which is still under the 1024px breakpoint, so the phone layout (and the dead drawer) stays. A breakpoint near 1024 is not a desktop-site-friendly breakpoint.

**Also noticed:** `.modal` has no max-height/overflow, so a 6-field form can clip on a short phone screen with the keyboard open. The first-login wizard ticket (6198) was written assuming the menu worked; it opens itself, so it is not blocked.

**Pattern:** when state toggles a class, a test (or a grep like the above) must assert the class exists in the stylesheet. A pure state test passes while the UI is dead.
