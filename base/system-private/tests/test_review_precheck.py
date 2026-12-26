#!/usr/bin/env python3
"""Tests for tools/review-precheck.ps1 (task 4007), against a fake `gh` so they need no network.

The fake `gh` answers `gh api -X GET <path>` from a fixture and logs every call, which also proves the
pre-check only ever sends GET requests.

Run:  python -m unittest tests.test_review_precheck   (from the repo root; needs pwsh or powershell;
      PRECHECK_TEST_SHELL=powershell runs it on Windows PowerShell 5.1)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "review-precheck.ps1"
SHELL = os.environ.get("PRECHECK_TEST_SHELL") or shutil.which("pwsh") or shutil.which("powershell")

FAKE_GH = r'''
import json, os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
fixture = json.load(open(os.environ["FAKE_GH_FIXTURE"], encoding="utf-8"))
state_path = os.environ["FAKE_GH_LOG"] + ".state"
state = json.load(open(state_path)) if os.path.exists(state_path) else {}
path = args[-1]
answers = fixture.get(path)
if answers is None:
    sys.stderr.write("gh: Not Found (HTTP 404)\n")
    sys.exit(1)
n = state.get(path, 0)
state[path] = n + 1
json.dump(state, open(state_path, "w"))
answer = answers[min(n, len(answers) - 1)]
if "fail" in answer:
    sys.stderr.write("gh: %s\n" % answer["fail"])
    sys.exit(1)
sys.stdout.write(json.dumps(answer["json"]))
'''

REPO = "acme/widgets"
SHA = "a" * 40


def pull(**overrides):
    base = {
        "title": "Add widget", "html_url": "https://github.com/acme/widgets/pull/5", "state": "open", "merged": False,
        "merged_at": None, "draft": False, "mergeable": True, "mergeable_state": "clean",
        "head": {"sha": SHA, "ref": "feat/widget"}, "base": {"ref": "develop"},
    }
    base.update(overrides)
    return base


def routes(pulls=None, runs=None, statuses=None, compare=None):
    r = {
        "repos/%s/pulls/5" % REPO: [{"json": p} for p in (pulls or [pull()])],
        "repos/%s/commits/%s/check-runs?per_page=100" % (REPO, SHA): runs if runs is not None else [{"json": {"total_count": 0, "check_runs": []}}],
        "repos/%s/commits/%s/status" % (REPO, SHA): statuses if statuses is not None else [{"json": {"state": "pending", "total_count": 0, "statuses": []}}],
        "repos/%s/compare/develop...%s" % (REPO, SHA): compare if compare is not None else [{"json": {"behind_by": 3, "ahead_by": 2}}],
    }
    return r


def run_ok(*checks):
    return [{"json": {"total_count": len(checks), "check_runs": [{"name": n, "status": s, "conclusion": c} for n, s, c in checks]}}]


def status_ok(*items):
    return [{"json": {"state": "x", "total_count": len(items), "statuses": [{"context": n, "state": s} for n, s in items]}}]


@unittest.skipUnless(SHELL, "needs pwsh or powershell")
class PrecheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        (self.dir / "fake_gh.py").write_text(FAKE_GH, encoding="utf-8")
        if os.name == "nt":
            (self.dir / "gh.cmd").write_text('@"%s" "%%~dp0fake_gh.py" %%*\r\n' % sys.executable, encoding="utf-8")
        else:
            shim = self.dir / "gh"
            shim.write_text('#!/bin/sh\nexec "%s" "$(dirname "$0")/fake_gh.py" "$@"\n' % sys.executable, encoding="utf-8")
            shim.chmod(0o755)
        self.log = self.dir / "calls.log"

    def precheck(self, route_table, *extra, repo=REPO, pr="5"):
        fixture = self.dir / "fixture.json"
        fixture.write_text(json.dumps(route_table), encoding="utf-8")
        env = dict(os.environ, PATH=str(self.dir) + os.pathsep + os.environ["PATH"],
                   FAKE_GH_FIXTURE=str(fixture), FAKE_GH_LOG=str(self.log))
        env.pop("GH_TOKEN", None)
        cmd = [SHELL, "-NoProfile", "-File", str(SCRIPT), "-Repo", repo, "-Pr", pr, "-PollSeconds", "0", *extra]
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120)
        data = json.loads(proc.stdout)
        return proc.returncode, data

    def calls(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]


class TestReportedFields(PrecheckCase):
    def test_open_pr_with_green_ci(self):
        code, d = self.precheck(routes(runs=run_ok(("build", "completed", "success"), ("lint", "completed", "skipped")),
                                       statuses=status_ok(("ci/legacy", "success"))))
        self.assertEqual(code, 0)
        self.assertTrue(d["ok"])
        self.assertEqual((d["state"], d["merged"], d["draft"]), ("open", False, False))
        self.assertEqual((d["head_sha"], d["head_ref"], d["base"]), (SHA, "feat/widget", "develop"))
        self.assertEqual((d["mergeable"], d["mergeable_state"]), (True, "clean"))
        self.assertEqual(d["ci"]["state"], "success")
        self.assertEqual((d["ci"]["total"], d["ci"]["passing"], d["ci"]["failing"], d["ci"]["pending"]), (3, 3, [], []))
        self.assertEqual((d["behind_by"], d["ahead_by"]), (3, 2))

    def test_only_get_requests_are_sent(self):
        self.precheck(routes())
        calls = self.calls()
        self.assertGreaterEqual(len(calls), 4)
        for args in calls:
            self.assertEqual(args[:3], ["api", "-X", "GET"], args)

    def test_failing_and_pending_checks_are_named(self):
        _, d = self.precheck(routes(runs=run_ok(("build", "completed", "failure"), ("e2e", "in_progress", None), ("lint", "completed", "success"))))
        self.assertEqual(d["ci"]["state"], "failure")
        self.assertEqual(d["ci"]["failing"], ["build"])
        self.assertEqual(d["ci"]["pending"], ["e2e"])

    def test_pending_only(self):
        _, d = self.precheck(routes(runs=run_ok(("e2e", "queued", None)), statuses=status_ok(("ci/legacy", "success"))))
        self.assertEqual(d["ci"]["state"], "pending")

    def test_failed_commit_status_counts(self):
        _, d = self.precheck(routes(statuses=status_ok(("ci/legacy", "error"))))
        self.assertEqual((d["ci"]["state"], d["ci"]["failing"]), ("failure", ["ci/legacy"]))

    def test_no_ci_at_all_is_none_not_success(self):
        _, d = self.precheck(routes())
        self.assertEqual((d["ci"]["state"], d["ci"]["total"]), ("none", 0))

    def test_unreadable_ci_is_unknown_not_none(self):
        denied = [{"fail": "Resource not accessible by personal access token (HTTP 403)"}]
        _, d = self.precheck(routes(runs=denied, statuses=denied))
        self.assertEqual(d["ci"]["state"], "unknown")
        self.assertEqual(len(d["ci"]["errors"]), 2)
        self.assertIn("HTTP 403", d["ci"]["errors"][0])

    def test_a_failure_still_shows_when_the_other_source_is_unreadable(self):
        denied = [{"fail": "Resource not accessible by personal access token (HTTP 403)"}]
        _, d = self.precheck(routes(runs=denied, statuses=status_ok(("ci/legacy", "failure"))))
        self.assertEqual(d["ci"]["state"], "failure")

    def test_conflicting_pr(self):
        _, d = self.precheck(routes(pulls=[pull(mergeable=False, mergeable_state="dirty")]))
        self.assertEqual((d["mergeable"], d["mergeable_state"]), (False, "dirty"))

    def test_compare_failure_is_reported_not_fatal(self):
        code, d = self.precheck(routes(compare=[{"fail": "Not Found (HTTP 404)"}]))
        self.assertEqual(code, 0)
        self.assertIsNone(d["behind_by"])
        self.assertIn("compare_error", d)


class TestMergeableAndState(PrecheckCase):
    def test_open_pr_with_null_mergeable_is_polled_until_computed(self):
        code, d = self.precheck(routes(pulls=[pull(mergeable=None, mergeable_state="unknown"), pull(mergeable=None, mergeable_state="unknown"), pull()]))
        self.assertEqual(code, 0)
        self.assertTrue(d["mergeable"])
        self.assertEqual(sum(1 for a in self.calls() if a[-1].endswith("/pulls/5")), 3)

    def test_still_null_after_the_polls_stays_null(self):
        _, d = self.precheck(routes(pulls=[pull(mergeable=None, mergeable_state="unknown")]), "-MergeablePolls", "2")
        self.assertIsNone(d["mergeable"])
        self.assertEqual(sum(1 for a in self.calls() if a[-1].endswith("/pulls/5")), 3)

    def test_merged_pr_is_not_polled_and_keeps_the_api_timestamp(self):
        merged = pull(state="closed", merged=True, merged_at="2026-10-13T22:40:18Z", mergeable=None, mergeable_state="unknown")
        code, d = self.precheck(routes(pulls=[merged]))
        self.assertEqual(code, 0)
        self.assertEqual((d["state"], d["merged"], d["merged_at"]), ("closed", True, "2026-10-13T22:40:18Z"))
        self.assertEqual(sum(1 for a in self.calls() if a[-1].endswith("/pulls/5")), 1)

    def test_draft_flag(self):
        _, d = self.precheck(routes(pulls=[pull(draft=True)]))
        self.assertTrue(d["draft"])


class TestFailures(PrecheckCase):
    def test_unknown_pr_gives_json_error_and_exit_1(self):
        code, d = self.precheck({}, pr="999")
        self.assertEqual(code, 1)
        self.assertFalse(d["ok"])
        self.assertIn("404", d["error"])

    def test_bad_repo_name_is_refused_before_any_call(self):
        code, d = self.precheck(routes(), repo="not a repo")
        self.assertEqual(code, 1)
        self.assertIn("owner/name", d["error"])
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
