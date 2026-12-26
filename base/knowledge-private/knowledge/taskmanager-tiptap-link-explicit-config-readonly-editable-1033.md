---
title: TaskManager MarkdownEditor — explicit Tiptap Link config, read-only editable mode, and a stale "no PR" technical note
source: JengoWork task 1033 (board 3, "Make links in task descriptions and comments always clickable and open in a new tab")
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, tiptap, markdown, playwright, verification, git-convention]
relevance_to_jengo: Reusable for any future TaskManager/JengoWork task touching MarkdownEditor.tsx, comment rendering, or Batch Review; also a caution about trusting a task's own "Technical notes" repo-convention claim over live git history.
---

# TaskManager MarkdownEditor: explicit Link config, read-only mode, live-verification gotchas

## Core Claims

1. `@tiptap/starter-kit` transitively depends on `@tiptap/extension-link` and auto-registers
   it unless explicitly disabled — its real bundled defaults are `autolink: true`,
   `openOnClick: true`, `HTMLAttributes: {target:'_blank', rel:'noopener noreferrer nofollow'}`.
   Pin it explicitly via `StarterKit.configure({ link: {...} })` (passes straight through to
   `Link.configure()` internally) rather than importing `@tiptap/extension-link` separately —
   importing it separately alongside bare `StarterKit` registers the extension twice.
2. Tiptap's own `clickHandler` plugin (the thing that makes clicking a link inside a
   contenteditable navigate instead of just placing a cursor) is unconditionally gated on
   `if (!view.editable) return false`. This looks backwards at first — it means the custom
   click-to-open plugin only runs in EDITABLE mode. It's correct: a non-editable ProseMirror
   doc renders the Link mark as a real `<a href target rel>` DOM element with no
   `contenteditable` wrapper, so the browser's native anchor-click behavior (including
   `target="_blank"` opening a real new tab) just works with zero plugin involvement. This
   means `editable: false` is a legitimate, low-effort way to reuse a Tiptap+Markdown+Link
   editor as a read-only renderer — same extensions, same Markdown parsing, same Link
   rendering, just skip the toolbar and set `editable: false` in `useEditor`'s config plus
   drop the bordered/padded wrapper CSS for a comment-list-style compact look.
3. `@tiptap/markdown` uses `marked` under the hood (not markdown-it/remark), and `marked`
   autolinks bare URLs (`See https://x.com` → `<a href="https://x.com">`) out of the box with
   zero `linkify`-style config flag needed — confirmed via a direct `node -e` check against
   the exact installed version. No extra plugin was needed to satisfy "bare URL renders as a
   clickable link" alongside the `[text](url)` Markdown-link case.
4. **This task's own "Technical notes" field claimed "commits straight to main, no PR" for
   the `<github-org>/taskmanager` repo — this was stale/wrong.** Live `git log --oneline` on
   `main` showed the 5 most recent entries were all PR-merge commits (`(#18)`, `(#17)`, `(#16)`,
   `(#15)`, `(#14)`), and `gh pr list --state all` showed dozens of real feature PRs. The
   standard worktree+PR+develop-base workflow applied normally; the note was ignored in favor
   of observed git history, per the general "trust git reality over a task's stated repo
   convention" principle.
5. This repo's `develop` was significantly ahead of `main` at task time (an opaque
   board/task-PublicId feature, `TaskEditor`'s `boardPublicId` prop, already on develop, not
   yet released to main) — `gh api repos/<o>/<r>/compare/develop...main` showing
   `{"ahead_by":1,"behind_by":1}` looked like a near-trivial divergence but was actually a full
   feature gap; the real signal was diffing the two branches' file contents directly
   (`git diff origin/main origin/develop -- <path>`), not trusting the ahead/behind counts
   alone. A worktree first branched off `origin/main` had to be rebuilt via
   `git rebase --onto origin/develop origin/main <branch>` once caught.
6. TaskManager's own Tasks-view / Batch-Review filter defaults to `handling: 'human'`, which
   server-side excludes any swimlane with `Automated: true` (`backlog`, `todo`, `review` in
   the default swimlane set — see `BoardsController.cs`'s seed list). A test item created in
   `backlog` for a live Playwright Batch-Review check will make "Start review batch" show
   `(0)` and stay disabled with no error — use a non-automated lane (e.g. `someday`,
   `needs input`) when seeding a task via the API for this kind of live verification.

## Architecture / Mechanism

```tsx
// frontend/src/MarkdownEditor.tsx
const LINK_OPTIONS = {
  autolink: true,
  openOnClick: true,
  HTMLAttributes: { target: '_blank', rel: 'noopener noreferrer' },
}
const EXTENSIONS = [
  StarterKit.configure({ link: LINK_OPTIONS }),
  TaskList, TaskItem.configure({ nested: true }), Markdown,
]

export function MarkdownEditor({ value, onChange, placeholder, editable = true }) {
  const editor = useEditor({
    extensions: [...EXTENSIONS, Placeholder.configure({ placeholder: placeholder || '' })],
    content: value, contentType: 'markdown', editable,
    editorProps: { attributes: { class: editable ? 'md-editor-content' : 'md-editor-content md-editor-content-readonly' } },
    // ...onUpdate etc unchanged
  })
  if (!editable) return <EditorContent editor={editor} />   // no toolbar, no bordered box
  return <div className="md-editor">...</div>
}
```

Comments (previously `<div className="comment-text">{c.comment_text}</div>`, zero link
handling) become `<MarkdownEditor value={c.comment_text} onChange={NOOP} editable={false} />`
inside the same wrapper `div`, in both `TaskEditor.tsx` and `BatchReview.tsx`. Batch Review's
description field (`<textarea className="batch-description">`) is replaced outright with the
real editable `<MarkdownEditor>`, matching the main task editor exactly rather than building a
second read-only-preview-only variant — simpler, and directly satisfies a Done-when item
phrased as "matching the main editor."

## Implications for Jengo

- When a task's "Technical notes" field asserts a repo convention (branch strategy, PR vs.
  direct-commit), verify it against `git log`/`gh pr list` before acting on it — it can be
  stale even when otherwise well-researched (this one correctly diagnosed the Tiptap/StarterKit
  Link default, just got the repo's commit convention wrong).
- For any future Tiptap-based read-only rendering need (not just TaskManager), `editable: false`
  + reusing the same extension list is cheaper than a separate markdown-to-HTML renderer
  (`react-markdown` etc.) and guarantees the read-only view can never drift from the editable
  one's Markdown dialect.
- Live-verifying TaskManager/JengoWork's Tasks view or Batch Review specifically: seed test
  items into a non-automated lane, not `backlog`.

## Connections to Existing Knowledge

- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — the `Auth:DevUser` bypass
  + `dotnet run --urls` recipe this task reused verbatim for its own live Playwright check.
- `taskmanager-no-worktree-repo-inherits-shared-clone-race.md` — a different repo-convention
  caution (some project repos genuinely DO forgo worktrees); this task is the converse case,
  a repo whose task-level note claimed no-PR/no-worktree but whose real convention was the
  opposite.

## Actionable Takeaways

- Treat a task's stated repo-convention note as a hypothesis, not ground truth — one
  `git log --oneline -15` on the target branch is cheap and decisive.
- `StarterKit.configure({ link: {...} })` is the correct way to pin a StarterKit-bundled
  sub-extension's options; don't import the sub-extension separately.
- `editable: false` on a Tiptap `useEditor` config is a legitimate "read-only renderer" mode,
  not just an accessibility toggle — links still render as clickable native anchors.
