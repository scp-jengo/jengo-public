#!/usr/bin/env python3
"""Tests for tools/validate-tool-registry.py (task 4007).

Run:  python -m unittest tests.test_validate_tool_registry   (from the repo root)
      python tests/test_validate_tool_registry.py
"""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "validate-tool-registry.py"

_spec = importlib.util.spec_from_file_location("validate_tool_registry", SCRIPT)
vtr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vtr)

AUTH = {
    "type": "api-key",
    "scoped": True,
    "key_source": "vault",
    "rate_limit_per_minute": 60,
    "health_check": "https://example.test/api/health",
}


def tool(**overrides):
    base = {
        "id": "demo-tool",
        "name": "Demo tool",
        "tier": 2,
        "destructive": False,
        "script": {"repo": "fake-repo", "path": "tools/demo.ps1"},
        "service": None,
        "endpoint": None,
        "exposure": "none",
        "next_step": "Promote when another system needs it.",
    }
    base.update(overrides)
    return base


def tier3(**overrides):
    fields = dict(
        id="demo-api", tier=3, service="gateway", endpoint="https://example.test/api/tools/demo",
        exposure="api-key", auth=copy.deepcopy(AUTH))
    fields.update(overrides)
    return tool(**fields)


def deploy(**overrides):
    return tool(id="deploy-pipeline", destructive=True, **overrides)


class ValidatorCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        (self.repo / "tools").mkdir()
        (self.repo / "tools" / "demo.ps1").write_text("# demo\n", encoding="utf-8")

    def registry(self, *tools):
        return {"schema_version": 1, "repos": {"fake-repo": str(self.repo)}, "tools": list(tools)}

    def problems(self, *tools):
        return vtr.validate(self.registry(*tools))

    def assertHas(self, problems, fragment):
        self.assertTrue(any(fragment in p for p in problems), "no problem containing %r in %r" % (fragment, problems))


class TestValidRegistries(ValidatorCase):
    def test_all_three_tiers_valid(self):
        t1 = tool(id="by-hand", tier=1, script=None)
        self.assertEqual(self.problems(t1, tool(), tier3(), deploy()), [])

    def test_script_in_registry_repo_resolves_from_registry_folder(self):
        reg = self.registry(tool(script={"repo": "jengo-registry-machine", "path": "tools/demo.ps1"}))
        self.assertEqual(vtr.validate(reg, self.repo), [])


class TestScriptPaths(ValidatorCase):
    def test_missing_script_path_fails(self):
        self.assertHas(self.problems(tool(script={"repo": "fake-repo", "path": "tools/nope.ps1"})), "script path does not exist")

    def test_tier2_and_3_need_a_script(self):
        self.assertHas(self.problems(tool(script=None)), "Tier 2 needs a script path")
        self.assertHas(self.problems(tier3(script=None)), "Tier 3 needs a script path")

    def test_tier1_must_not_claim_a_script(self):
        self.assertHas(self.problems(tool(tier=1)), "Tier 1 means nothing is saved yet")

    def test_path_cannot_escape_the_repo(self):
        for bad in ("../outside.ps1", "/etc/passwd", "C:/Windows/notepad.exe", "tools/../../x"):
            with self.subTest(path=bad):
                self.assertHas(self.problems(tool(script={"repo": "fake-repo", "path": bad})), "relative to its repo")

    def test_unknown_repo_has_no_root(self):
        self.assertHas(self.problems(tool(script={"repo": "ghost", "path": "a.ps1"})), "has no root")


class TestTier3Minimum(ValidatorCase):
    def test_tier3_without_auth_fails(self):
        t = tier3()
        del t["auth"]
        self.assertHas(self.problems(t), "Tier 3 entry without key auth")

    def test_each_missing_part_of_the_minimum_is_named(self):
        cases = {
            "type": ({"type": "none"}, "auth.type"),
            "scoped": ({"scoped": False}, "auth.scoped"),
            "vault": ({"key_source": "env"}, "auth.key_source"),
            "rate limit zero": ({"rate_limit_per_minute": 0}, "auth.rate_limit_per_minute"),
            "rate limit bool": ({"rate_limit_per_minute": True}, "auth.rate_limit_per_minute"),
            "health check": ({"health_check": ""}, "auth.health_check"),
        }
        for label, (patch, fragment) in cases.items():
            with self.subTest(label):
                t = tier3()
                t["auth"].update(patch)
                self.assertHas(self.problems(t), fragment)

    def test_tier3_needs_endpoint_and_api_key_exposure(self):
        self.assertHas(self.problems(tier3(exposure="none")), "exposure 'api-key'")
        self.assertHas(self.problems(tier3(endpoint=None)), "needs an endpoint")

    def test_endpoint_and_api_key_exposure_need_tier3(self):
        self.assertHas(self.problems(tool(endpoint="https://example.test/x", exposure="api-key")), "only Tier 3 has an endpoint")
        self.assertHas(self.problems(tool(exposure="api-key")), "needs Tier 3")


class TestDeployIsNeverExposed(ValidatorCase):
    def test_exposed_deploy_fails(self):
        self.assertHas(self.problems(deploy(exposure="api-key")), "exposed deploy/destructive tool")

    def test_deploy_with_an_endpoint_fails(self):
        self.assertHas(self.problems(deploy(endpoint="https://example.test/api/tools/deploy")), "must not have an endpoint")

    def test_deploy_cannot_be_tier3(self):
        self.assertHas(self.problems(deploy(tier=3, service="gateway", endpoint="https://example.test/d", exposure="api-key", auth=copy.deepcopy(AUTH))),
                       "cannot be Tier 3")

    def test_deploy_id_must_be_marked_destructive(self):
        self.assertHas(self.problems(tool(id="deploy-pipeline", destructive=False)), "destructive must be true")
        for word in ("delete-old-runs", "purge-cache", "drop-tables", "wipe-disk", "apply-migrations"):
            with self.subTest(word):
                self.assertHas(self.problems(tool(id=word, destructive=False)), "destructive must be true")

    def test_destructive_flag_alone_is_enough(self):
        self.assertHas(self.problems(tool(destructive=True, exposure="api-key")), "exposed deploy/destructive tool")


class TestShape(ValidatorCase):
    def test_duplicate_id_unknown_field_and_bad_tier(self):
        self.assertHas(self.problems(tool(), tool()), "duplicate id")
        self.assertHas(self.problems(tool(colour="red")), "unknown field 'colour'")
        self.assertHas(self.problems(tool(tier=4)), "tier must be 1, 2 or 3")
        self.assertHas(self.problems(tool(tier=True)), "tier must be 1, 2 or 3")

    def test_missing_fields_and_empty_next_step(self):
        t = tool()
        del t["exposure"]
        self.assertHas(self.problems(t), "missing field 'exposure'")
        self.assertHas(self.problems(tool(next_step=" ")), "next_step")

    def test_registry_level_problems(self):
        self.assertHas(vtr.validate([]), "top level must be a JSON object")
        self.assertHas(vtr.validate({"schema_version": 2, "tools": [tool()]}), "schema_version must be 1")
        self.assertHas(vtr.validate({"schema_version": 1, "tools": []}), "non-empty list")


class TestOnline(unittest.TestCase):
    def setUp(self):
        self._orig = vtr._http
        self.addCleanup(lambda: setattr(vtr, "_http", self._orig))

    def run_online(self, answers):
        calls = []

        def fake(method, url, body=None, timeout=10):
            calls.append((method, url))
            return answers[url]

        vtr._http = fake
        reg = {"tools": [tier3(), tool(id="tier-two")]}
        return vtr.check_online(reg), calls

    def test_gated_route_and_healthy_service_pass(self):
        problems, calls = self.run_online({
            "https://example.test/api/tools/demo": (401, "application/json; charset=utf-8"),
            "https://example.test/api/health": (200, "application/json"),
        })
        self.assertEqual(problems, [])
        self.assertEqual([m for m, _ in calls], ["POST", "GET"])

    def test_redirect_spa_and_open_route_fail(self):
        for status, ctype in ((302, ""), (404, "application/json"), (200, "text/html"), (401, "text/html")):
            with self.subTest(status=status, ctype=ctype):
                problems, _ = self.run_online({
                    "https://example.test/api/tools/demo": (status, ctype),
                    "https://example.test/api/health": (200, "application/json"),
                })
                self.assertEqual(len(problems), 1)
                self.assertIn("expected 401/403 JSON", problems[0])

    def test_unreachable_and_unhealthy(self):
        problems, _ = self.run_online({
            "https://example.test/api/tools/demo": (None, "URLError: down"),
            "https://example.test/api/health": (503, "application/json"),
        })
        self.assertEqual(len(problems), 2)
        self.assertIn("unreachable", problems[0])
        self.assertIn("answered 503", problems[1])


class TestCommandLine(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        (self.dir / "demo.ps1").write_text("# demo\n", encoding="utf-8")

    def write(self, *tools):
        path = self.dir / "tools-registry.json"
        path.write_text(json.dumps({"schema_version": 1, "tools": list(tools)}), encoding="utf-8")
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, timeout=60)

    def scratch_tool(self, **overrides):
        # the registry's own folder is the root of jengo-registry-machine, so scripts sit next to the file
        return tool(script={"repo": "jengo-registry-machine", "path": "demo.ps1"}, **overrides)

    def test_exit_0_for_a_valid_registry(self):
        result = self.run_cli("--registry", str(self.write(self.scratch_tool())))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("OK tools-registry.json: 1 tools", result.stdout)

    def test_exit_1_when_deploy_is_marked_exposed(self):
        path = self.write(self.scratch_tool(), self.scratch_tool(id="deploy-pipeline", destructive=True, exposure="api-key"))
        result = self.run_cli("--registry", str(path))
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR deploy-pipeline: exposed deploy/destructive tool", result.stdout)

    def test_exit_1_for_missing_file_and_bad_json(self):
        self.assertEqual(self.run_cli("--registry", str(self.dir / "absent.json")).returncode, 1)
        bad = self.dir / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        result = self.run_cli("--registry", str(bad))
        self.assertEqual(result.returncode, 1)
        self.assertIn("INVALID", result.stdout)

    def test_exit_2_for_usage_errors(self):
        self.assertEqual(self.run_cli("--no-such-flag").returncode, 2)


if __name__ == "__main__":
    unittest.main()
