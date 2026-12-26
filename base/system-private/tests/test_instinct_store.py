#!/usr/bin/env python3
"""Tests for the store lookup in tools/instinct.py (task 4007).

Run:  python -m unittest tests.test_instinct_store   (from the repo root)
"""
import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "instinct.py"
_spec = importlib.util.spec_from_file_location("instinct_under_test", SCRIPT)
instinct = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(instinct)

TAIL = os.path.join("instincts", "instincts.jsonl")


class TestStoreLookup(unittest.TestCase):
    def test_explicit_file_wins(self):
        with mock.patch.dict(os.environ, {"JENGO_INSTINCT_STORE": "X:/somewhere/store.jsonl", "KNOWLEDGE_PRIVATE": tempfile.gettempdir()}):
            self.assertEqual(instinct._resolve_store(), "X:/somewhere/store.jsonl")

    def test_knowledge_private_env_is_used_when_it_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"KNOWLEDGE_PRIVATE": tmp}):
                os.environ.pop("JENGO_INSTINCT_STORE", None)
                self.assertEqual(instinct._resolve_store(), os.path.join(tmp, TAIL))

    def test_a_knowledge_private_env_that_does_not_exist_is_skipped(self):
        with mock.patch.dict(os.environ, {"KNOWLEDGE_PRIVATE": "Q:/does/not/exist"}):
            os.environ.pop("JENGO_INSTINCT_STORE", None)
            self.assertNotIn("Q:", instinct._resolve_store())


class TestAddWritesTheResolvedStore(unittest.TestCase):
    def test_add_creates_the_store_and_the_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "instincts", "instincts.jsonl")
            with mock.patch.object(instinct, "STORE", store):
                args = mock.Mock(trigger="A tool is done by hand a 3rd time", action="Save it as a script", project=None, confidence=0.5, source="test")
                with contextlib.redirect_stdout(io.StringIO()):
                    instinct.cmd_add(args)
                rows = instinct.load()
            self.assertEqual(len(rows), 1)
            self.assertEqual((rows[0]["confidence"], rows[0]["scope"], rows[0]["status"]), (0.5, "global", "active"))


if __name__ == "__main__":
    unittest.main()
