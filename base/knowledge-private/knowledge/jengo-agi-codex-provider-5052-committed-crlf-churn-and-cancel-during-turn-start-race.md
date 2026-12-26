# Codex provider (task 5052): committed CRLF churn hid the real diff; cancel during turn/start sent no interrupt

* PR #249 (<github-org>/jengo-agi, feat/5052-codex-provider) arrived with a diff of +27k/-20k lines: develop is LF, the
  branch had whole-file CRLF committed for 9 modified files (a prior session's checkout/tool wrote CRLF). `grep -q $'\r'`
  in Git Bash did NOT detect it; Python `count(b'\r\n')` did. Fix: rewrite CRLF->LF for files that are LF on develop,
  commit as its own commit, THEN merge develop (merging first would conflict on every line). Real diff: ~6.6k lines.
  Check with `git diff --numstat origin/develop...HEAD` and `git diff -w --ignore-cr-at-eol --numstat`.
* Real bug found via a load-sensitive test: a stop arriving while `turn/start` was in flight cancelled the request, so no
  turn id was learned and `turn/interrupt` was never sent (the process kill was the only stop). Fix: give the turn/start
  response a 3 s grace after cancellation (linked CTS), so the pump can interrupt. Full suite was flaky on a busy host
  until then; 3 consecutive runs 1194/1194 after.
* Installed Codex 0.153.4: `codex app-server generate-json-schema --out <dir>` produces ClientRequest.json/ServerRequest.json;
  unauthenticated `account/read` returns `{account:null, requiresOpenaiAuth:true}`. An authenticated run needs a person's
  device-code login (task moved to needs input).
