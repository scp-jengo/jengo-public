# TaskManager 5984: "task detail scrolls back, end of comments unreachable" = two bugs (2026-10-20)

Task 5984 (JengoWork board 3), reported by the owner in meeting A8NAKO. Refinement handler pass; the task had already been walked to `plan backlog` (confirmed quote v2 = 160, bound to the description's spec hash) by the ChatGPT connector 23 s after dispatch, so the spec went into a task comment, not the description. Handler run 62 stayed `superseded`.

## Root causes (reproduced in a real browser, develop 73fd6199)

1. **Duplicate React key (admin users only).** `TaskDetailPanel.tsx` renders `<SubtasksPanel key={detail.task.id}>` and, for admins, `<TaskCommercialLoopPanel key={itemId}>` as siblings. `itemId === detail.task.id`, so React warns "Encountered two children with the same key" and, on every re-render after the first, leaks another copy of the Sub-tasks section into the DOM (no `removeChild`, old copies stay on "Loading...") and refetches `/api/items/{id}/hierarchy`. Measured on a 61-comment task: 115 Sub-tasks sections and 114 hierarchy requests within 3 s of reaching the bottom, `scrollHeight` growing ~1,100 px per 0.4 s. Re-renders are triggered by the pinned-comment IntersectionObserver (bug 2) as soon as the user nears the end. Fix verified on the dev build: `key={'commercial-' + itemId}` -> 1 section, 2 requests, 0 warnings, bounded height.
2. **Pinned-newest-comment feedback loop (all users).** The pinned copy (task 4913, 96 px) lives IN FLOW inside the sticky `.task-detail-bottom-bar`, so it adds 96 px of scroll room. At the end of the thread: newest comment enters the observer window -> pin hides -> 96 px of room vanishes -> browser clamps `scrollTop` by 96 -> comment drops out of the window (rootMargin is constant `barHeight + 96`) -> pin returns -> repeat. Measured: 18 flips / 10 s at rest (1366x768 single-scroller layout), 7 flips / 8 s (1440x900 with the nested 220 px list), `scrollTop` moving backwards 11 times during a downward wheel. Candidate fixes NOT yet tried: take the pin out of flow (absolute, above the bar) or reserve its height permanently; hysteresis in the observer; keep `bottomInset` consistent with whichever.
3. Minor, production build only: on tall screens the 220 px `.comment-list` scroller opened at its oldest comment (the `scrollTop = scrollHeight` effect runs before the markdown editors have laid out).

Ruled out: time-based resets. 35 s idle (15 s lane check, 30 s presence heartbeat, 30 s Needs-attention poll is a different component) moved nothing on the desktop layout.

## Why only some people see it

Bug 1 needs `isAdmin && !me?.isAgent` (Commercial loop panel is admin-only). Bug 2 needs the thread end in view. A single-scroller layout (`max-width:1099px` or `max-height:800px`, App.css ~L6336) is the laptop / shared-screen case.

## Method that found it (reusable)

- Seed a throwaway TaskManager: `dotnet TaskManager.Api.dll` from a detached `origin/develop` worktree with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://localhost:<free port>`, `ConnectionStrings__Default=Data Source=C:\temp\x.db` (Auth:DevUser signs in via `GET /api/auth/login`; ports 5230/5310 are other sessions'). `npm ci` then `npm run build` in `frontend/` writes the SPA to `TaskManager.Api/wwwroot`. Start servers with `Start-Process -PassThru` and kill by PID tree.
- Do NOT start two `npm ci` runs in one directory (a first run launched from a shell that "failed" kept running and corrupted the second; `node_modules` ended with 10 entries and `tsc` could not find `vite/client`).
- Dev mode for React names/warnings: a throwaway `vite.repro.config.ts` that `mergeConfig`s the repo config and points `server.proxy` at the scratch API port. The duplicate-key warning appeared immediately in the console.
- The tell that it was a DOM leak, not CSS: patch `Node.prototype.insertBefore/appendChild/removeChild` via `add_init_script` and count insertions of the suspect class (102 inserts, 0 removes), plus count the API requests (`/hierarchy` x114).
- Seed (stdlib only): login `GET /api/auth/login`, `POST /api/boards {name}`, `POST /api/items {boardId, swimlaneId: lanes[0].id, title}`, 60x `POST /api/v2/task/{id}/comment {comment_text}` (~330 chars each, markdown list every 7th).
- Measure (Playwright, `viewport 1366x768`): host scroller is `.task-editor-detail` (board editor) / `.slideover-body` (Needs-attention slide-over) / `.batch-body`. Sample `[scrollTop, scrollHeight, !!document.querySelector('.pinned-comment')]` every 250 ms after `host.scrollTop = host.scrollHeight`; count pin flips and `.task-detail-panel > section.subtasks-section` elements; wheel with `page.mouse.wheel(0, 200)` every 50 ms over `x=W/2,y=300` and flag any `scrollTop` decrease > 30.

## Process notes

- `report_handler_outcome` does not exist as a tool and the dispatch carries no correlation id (task 5958); the outcome was posted as a comment. Same as the 5972 stale-dispatch pattern: when the activity log shows `moved ... via ChatGPT connector` right after the dispatch timestamp, the run is stale; deliver the analysis as a comment and do not touch fields the quote is bound to.
- Editing a task's description changes `SpecHash.Compute(item)` and invalidates a confirmed quote (`CommercialController` compares `quote.SpecHash` to the current hash); check `quote_status` before PUTting a description on a task past quotation.
- Siblings with overlapping symptoms: 5905 (page scrolls back to top on comment click; may be bug 1), 5900 (NHA detail layout, single page scrollbar), 6010, 5997, 5976.

## Scripts (stdlib seed + Playwright measurement; both used as-is on 2026-10-20)

Seed (`python seed.py http://localhost:5384` prints board/lane/item JSON; the task URL is `/board/<board.publicId>/task/<item.publicId>`):

```python
"""Seed a board + a task with a long comment thread into a throwaway TaskManager (task 5984 repro).
Usage: python repro5984_seed.py <base_url>   (dev-auth bypass; prints JSON with ids)."""
import json, sys, urllib.request, http.cookiejar

base = sys.argv[1].rstrip('/')
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={'Content-Type': 'application/json'})
    with op.open(req) as r:
        raw = r.read().decode()
        try:
            return json.loads(raw)
        except Exception:
            return raw


op.open(base + '/api/auth/login').read()  # dev bypass sign-in (cookie lands in the jar)
board = call('POST', '/api/boards', {'name': 'Repro 5984'})
lanes = call('GET', f"/api/boards/{board['id']}/swimlanes")
print('lanes', [(l['id'], l['name']) for l in lanes], file=sys.stderr)
lane = lanes[0]
item = call('POST', '/api/items', {'boardId': board['id'], 'swimlaneId': lane['id'],
                                   'title': 'Repro 5984 long thread',
                                   'description': 'Scroll repro task with a long comment thread.'})
print('item keys', list(item.keys()), file=sys.stderr)
filler = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 6).strip()
for i in range(1, 61):
    text = f"**Comment {i}** - " + filler
    if i % 7 == 0:
        text += "\n\n- bullet one\n- bullet two\n- bullet three"
    call('POST', f"/api/v2/task/{item['id']}/comment", {'comment_text': text})
call('POST', f"/api/v2/task/{item['id']}/comment",
     {'comment_text': '**What I need from you:** NEWEST-COMMENT-MARKER - decide A or B.'})
print(json.dumps({'board': board, 'lane': lane, 'item': item, 'lanes': lanes}))
```

Measurement (expected on develop 73fd6199, admin, 1366x768: sub-tasks sections and hierarchy requests keep climbing, pin flips > 0, backwards scroll > 0; after the fixes: 1 section, 2 requests, 0 flips, 0 backwards):

```python
import sys
from playwright.sync_api import sync_playwright
base, board, task, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])   # e.g. http://localhost:5384 <boardPublicId> <taskPublicId> 1366 768
S = """() => { const h = document.querySelector('.task-editor-detail'); return [Math.round(h.scrollTop), h.scrollHeight,
  !!document.querySelector('.pinned-comment'), document.querySelectorAll('.task-detail-panel > section.subtasks-section').length] }"""
with sync_playwright() as p:
    page = p.chromium.launch().new_context(viewport={'width': W, 'height': H}).new_page()
    hier = []; page.on('request', lambda r: hier.append(r.url) if '/hierarchy' in r.url else None)
    page.goto(base + '/api/auth/login'); page.goto(f'{base}/board/{board}/task/{task}')
    page.wait_for_selector('.task-detail-panel .comment-list li', timeout=60000); page.wait_for_timeout(2500)
    page.evaluate("() => { const h = document.querySelector('.task-editor-detail'); h.scrollTop = h.scrollHeight; }"); page.wait_for_timeout(1000)
    s = []
    for _ in range(40): s.append(page.evaluate(S)); page.wait_for_timeout(250)
    print('pin flips in 10 s at rest:', sum(1 for a, c in zip(s, s[1:]) if a[2] != c[2]), '| sub-tasks sections:', s[-1][3], '| hierarchy requests:', len(hier), '| scrollHeight', s[0][1], '->', s[-1][1])
    page.evaluate("() => { document.querySelector('.task-editor-detail').scrollTop = 0 }"); page.wait_for_timeout(800)
    page.mouse.move(W // 2, 300); tr = []
    for _ in range(100): page.mouse.wheel(0, 200); page.wait_for_timeout(120); tr.append(page.evaluate(S))
    print('scrollTop moved BACKWARDS during a downward wheel:', sum(1 for a, c in zip(tr, tr[1:]) if c[0] < a[0] - 30), 'times')
```
