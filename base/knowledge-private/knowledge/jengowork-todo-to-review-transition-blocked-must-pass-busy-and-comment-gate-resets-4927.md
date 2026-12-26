# JengoWork: todo -> review is not an allowed transition; the comment gate re-arms after the busy step (task 4927)

Observed 2026-10-09 on board 87 (Jengo Open Source Release), TODO dispatch of task 4927.

- `PUT status=review` from `todo` returned HTTP 200 with body `transition from 'todo' to 'review' is not in the allowed transitions configured for this lane` (no `err` key, so it is easy to read as success). Status stayed `todo`.
- The lane path is `todo -> busy -> review`. `PUT status=busy` worked.
- The following `PUT status=review` then returned the score/comment gate body `{"gate":"comment","missing":["comment"]}`: the comment I had posted BEFORE the busy step did not count. A new comment posted AFTER the busy step, then the PUT, succeeded.

How to apply: on this board, post the completion comment, then step `busy`, then post a second one-line comment, then `review`. Always read the PUT response body and re-GET the status. Do not put `implementation_confidence` in a PUT that is rejected by the transition check; it did land in a separate later read (72), so the score write is independent, but verify it.

Related: the earlier note that the comment gate demands a fresh comment (task 4928 review session), and the lane note in memory for jengo-agi 5052 (TODO and REVIEW sessions pass through busy).
