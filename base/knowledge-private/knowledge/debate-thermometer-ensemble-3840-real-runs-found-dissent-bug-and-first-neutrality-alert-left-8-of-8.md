# Debate Thermometer 3840: ensemble + neutrality check, real runs found a bug and a real bias signal

Task 3840 (board 73), PR #18 (<github-org>/debate-thermometer, base master, not deployed). Date 2026-09-24.

## What shipped
- `ensemble.py` (pure aggregation: median + spread = half the range, decided only on a majority of runs, representative run = agrees with the majority and nearest the median), `pipeline.run_measurements` (parallel runs, failed runs dropped, < 2 survivors = failure), `pipeline.cluster_winners` (one LLM call that decides which differently worded winners are the same camp; doubt = different; failure falls back to exact labels).
- `neutrality.py` + `neutrality/testset.json` (12 real NL debates, 6 left-published, 6 right-published), `/methodologie` NL+EN, `review` status (machine/reviewed, tied to `source_hash`), spread on report/print/index card.

## Lessons
1. **Adopt an abandoned WIP worktree, but check its age first.** The worktree had ~780 uncommitted lines from a session that died ~7.5 h earlier (files untouched since, no python/claude process working in it, no PR beyond the draft stub). Checkpoint-commit, push, then verify; do not redo. 103 tests were already green, so the remaining work was verification, not writing.
2. **Real runs found what 103 unit tests did not.** The dissent line ("other runs named ...") was derived from label *strings*, while the decision used the matcher's *groups*: on a real 3-of-3 verdict it listed 'De Vos-verdedigers' as dissent. Rule: whatever an LLM-driven equivalence step decides, derive every reported consequence from that same grouping, never from a second string comparison. Tests written from the author's model had used identical labels, so they could not see it.
3. **A forced-disagreement case cannot come from a real run**: render the undecided path by patching a scratch report JSON (`decided: false`), then screenshot it.
4. **Neutrality check first real result (12/12 measured, 1 run each): left camp wins 8/8 decided conversations (p = 0.008, alert), comments 4/0 (p = 0.125, watch)**; right-published videos get "nobody" far more often; mean temperature left-framed 65 vs right-framed 72. Side classification checked by hand against the winner labels: correct. Caveats: n = 8, no ground truth, agent-proposed set, comment winners are commenter tribes. It is a smoke alarm; the owner decides about publishing it and about a `--runs 3` rerun.
5. Traps hit: gh under the ambient a client token cannot see the repo (use vault PAT as inline GH_TOKEN, push through `user@example.com<github-org>:` URL, worktree `origin` is https and would fail); YouTube subtitle fetch is transiently 429 (a full re-measure then silently drops the conversation part, same as master); `Â·` mojibake in `i18n/*.json` is on master, not mine.

## Verification recipe
Copy `C:\deployed\debate-thermometer\data` to a scratch dir, `DEBAT_DATA_DIR` + `DEV_FAKE_LOGIN=1` + second port, `POST /remeasure {"full":true,"runs":3}`, poll `/status/<job>`; `neutrality.py run --runs 1 --shard K/3` in 3 processes (~8 min for all 12), `neutrality.py report run-*.json`. Stop the server by its recorded PID only.

Related: [[debate-thermometer-monitoring-3838-scheduler-tick-through-the-service-real-run-found-base-path-and-json-flake]] (same lesson: run the real thing once), [[debate-thermometer-translation-3799-owner-moved-to-acceptance-mid-session-llm-json-shape-guard]] (STM status model reused for `review`).
