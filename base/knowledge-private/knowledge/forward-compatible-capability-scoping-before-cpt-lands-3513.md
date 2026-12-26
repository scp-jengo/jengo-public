# Forward-compatible map_meta_cap/pre_get_posts scoping before the CPT it targets is registered (task 3513)

Task 3513 (a client project / visit-platform, `visit_ondernemer` role +
org-scoped capabilities) named `avatar-jobs` as one of six domains an
ondernemer must be scoped to, but the CPT that would back it
(`visit_avatar_job`, task 3509) was still `todo` at dispatch time — all of
Avatar Studio 1/6-4/6 were `todo`. The PROSE-DECLARED PREDECESSOR /
unmeetable-AC guidance in the TODO dispatch prompt would normally treat a
Done-when item that references not-yet-existing infrastructure as
structurally blocked.

That guidance doesn't apply when the work being built is an **authorization
layer keyed by a string identifier** (a post_type slug, a capability name)
rather than something that calls into the predecessor's actual code. WP's
`map_meta_cap`/`pre_get_posts` filters match on `$post->post_type === '...'`
at request time — they don't care whether `register_post_type()` for that
slug has ever run. A filter written against the *documented* slug and
capability convention is a correct, inert no-op until the CPT exists, and
activates correctly the moment it does, with zero further changes required
— *provided* the guessed convention (here: default `capability_type =>
'post'`, ownership via `post_author`) matches what the predecessor actually
ships.

In this case task 3509's own description had already committed to the
convention in its text ("Capability-gate: edit_posts (admins nu,
ondernemersrol later)"), which was the signal that made the guess
low-risk rather than speculative. Confirmed correct when PR #296 (task
3509) merged into develop mid-session: the real `AvatarStudio.php` used
`'capability_type' => 'post'` and gated job access by
`(int) $job->post_author !== get_current_user_id()` — exactly what
[[jengo-knowledge-private/knowledge (this task's own PR #297)]] had already
written, cross-checked, zero code changes needed.

**When to apply this pattern instead of blocking:** the current task builds
scoping/capability/permission logic (not business logic) for a CPT named in
a sibling task's description, and that sibling description states (or the
codebase's established convention for every other CPT in the plugin
implies) the capability_type/ownership model explicitly enough to write
against it with confidence. State the forward-compatibility explicitly in
the PR/AGENT_PROGRESS.md (what slug, what convention, what happens when the
predecessor lands) so a reviewer isn't confused why code references a type
that doesn't exist in the same PR's diff.

**When NOT to apply it:** the current task needs to call the predecessor's
actual functions/classes, needs UI/data the predecessor produces, or the
predecessor's capability convention isn't documented anywhere and would be
a real guess. Those cases are still genuinely blocked per the
unmeetable-AC guidance.

See also: reused a single ownership-resolution function
(`VISIT_Ondernemer_Ownership::organization_id_for_post()`) for BOTH the
`map_meta_cap` allow/deny decision AND the `pre_get_posts` list-query
scoping, instead of re-implementing the hierarchy walk twice — this is a
general pattern worth repeating whenever a capability check and a list
filter need to agree on the same ownership definition: write it once, call
it from both places, so the two can never drift apart.
