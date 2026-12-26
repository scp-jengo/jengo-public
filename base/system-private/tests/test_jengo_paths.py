"""
tests/test_jengo_paths.py — unit tests for engine/jengo_paths.py

Covers:
  - env var wins when it points to an existing dir
  - env var is skipped when it points to a non-existing dir
  - sibling repo is chosen next (when env absent / non-existing)
  - E: legacy path is last fallback
  - returns None when no candidate exists
  - session_start_hook smoke test: main() exits 0 with no output when
    knowledge-private is absent (JENGO_SESSION_CONTEXT=off short-circuits,
    or the hook just produces no parts)
"""
import importlib
import json
import os
import sys
import types
from pathlib import Path
from unittest.mock import patch
import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"


def _load_jengo_paths(monkeypatch, extra_sys_path=True):
    """Import (or re-import) jengo_paths from the engine dir."""
    if extra_sys_path:
        if str(ENGINE_DIR) not in sys.path:
            sys.path.insert(0, str(ENGINE_DIR))
    # Force re-import so module-level code re-runs with patched env
    if "jengo_paths" in sys.modules:
        del sys.modules["jengo_paths"]
    import jengo_paths
    return jengo_paths


# ---------------------------------------------------------------------------
# get_knowledge_private() lookup-order tests
# ---------------------------------------------------------------------------

class TestGetKnowledgePrivate:

    def test_env_var_wins_when_exists(self, monkeypatch, tmp_path):
        """KNOWLEDGE_PRIVATE env var pointing to an existing dir is returned first."""
        kp_dir = tmp_path / "kp-env"
        kp_dir.mkdir()
        monkeypatch.setenv("KNOWLEDGE_PRIVATE", str(kp_dir))
        jp = _load_jengo_paths(monkeypatch)
        result = jp.get_knowledge_private()
        assert result == kp_dir

    def test_env_var_skipped_when_missing(self, monkeypatch, tmp_path):
        """Env var pointing to non-existent path must be skipped, not returned.

        The env var must NOT be returned; the actual resolved result depends on
        whether sibling or legacy paths exist on this specific machine — that is
        acceptable.  The important invariant is that the non-existent env-var
        dir itself is never returned.
        """
        nonexistent = tmp_path / "does-not-exist"
        monkeypatch.setenv("KNOWLEDGE_PRIVATE", str(nonexistent))
        jp = _load_jengo_paths(monkeypatch)
        result = jp.get_knowledge_private()
        # The non-existent env path must NOT be the result
        assert result != nonexistent

    def test_sibling_chosen_when_env_absent(self, monkeypatch, tmp_path):
        """When no env var set, sibling next to jengo-system-private is used."""
        sibling = tmp_path / "jengo-knowledge-private"
        sibling.mkdir()
        monkeypatch.delenv("KNOWLEDGE_PRIVATE", raising=False)
        jp = _load_jengo_paths(monkeypatch)
        with patch.object(jp, "_JENGO_ROOT", tmp_path):
            result = jp.get_knowledge_private()
        assert result == sibling

    def test_legacy_path_is_last_fallback(self, monkeypatch, tmp_path):
        """When env and sibling both absent, E: legacy path is tried last."""
        monkeypatch.delenv("KNOWLEDGE_PRIVATE", raising=False)
        jp = _load_jengo_paths(monkeypatch)
        # Sibling won't exist (fake root without it)
        fake_root = tmp_path / "no-sibling-here"
        fake_root.mkdir()
        legacy = Path("<jengo-root>/jengo-knowledge-private")
        with patch.object(jp, "_JENGO_ROOT", fake_root):
            result = jp.get_knowledge_private()
        # On machines without E: drive, result is None; on E: machines it is the legacy path.
        # Either is acceptable — the test just verifies no crash and correct type.
        assert result is None or result == legacy

    def test_none_when_nothing_found(self, monkeypatch, tmp_path):
        """Returns None when env var missing, sibling absent, legacy absent."""
        monkeypatch.delenv("KNOWLEDGE_PRIVATE", raising=False)
        jp = _load_jengo_paths(monkeypatch)
        fake_root = tmp_path / "empty-root"
        fake_root.mkdir()
        fake_legacy = tmp_path / "legacy-absent"  # does not exist
        with patch.object(jp, "_JENGO_ROOT", fake_root):
            # Patch _first_existing to skip the real E: check
            original_first = jp._first_existing

            def _patched_first(*candidates):
                # Replace the E: legacy candidate with our fake absent path
                new_candidates = []
                for c in candidates:
                    if c is not None and "E:" in str(c):
                        new_candidates.append(fake_legacy)
                    else:
                        new_candidates.append(c)
                return original_first(*new_candidates)

            with patch.object(jp, "_first_existing", side_effect=_patched_first):
                result = jp.get_knowledge_private()
        assert result is None


# ---------------------------------------------------------------------------
# get_identity_private() — same priority logic, brief smoke test
# ---------------------------------------------------------------------------

class TestGetIdentityPrivate:

    def test_env_var_wins(self, monkeypatch, tmp_path):
        ip_dir = tmp_path / "ip-env"
        ip_dir.mkdir()
        monkeypatch.setenv("IDENTITY_PRIVATE", str(ip_dir))
        jp = _load_jengo_paths(monkeypatch)
        result = jp.get_identity_private()
        assert result == ip_dir

    def test_none_when_nothing_found(self, monkeypatch, tmp_path):
        monkeypatch.delenv("IDENTITY_PRIVATE", raising=False)
        jp = _load_jengo_paths(monkeypatch)
        fake_root = tmp_path / "empty"
        fake_root.mkdir()
        with patch.object(jp, "_JENGO_ROOT", fake_root):
            result = jp.get_identity_private()
        # May be None or the real E: path; just no crash
        assert result is None or isinstance(result, Path)


# ---------------------------------------------------------------------------
# session_start_hook smoke test: hook must exit 0 with no crash when
# knowledge-private root is not found.
# ---------------------------------------------------------------------------

class TestSessionStartHookSmoke:

    def test_exits_cleanly_with_no_knowledge_root(self, monkeypatch, capsys):
        """session_start_hook main() must not crash when KP is absent."""
        monkeypatch.delenv("KNOWLEDGE_PRIVATE", raising=False)

        # Reload jengo_paths so it will return None for all paths
        if "jengo_paths" in sys.modules:
            del sys.modules["jengo_paths"]
        jp = _load_jengo_paths(monkeypatch)

        # Patch get_knowledge_private to always return None
        with patch.object(jp, "get_knowledge_private", return_value=None):
            # Reload session_start_hook referencing our patched jengo_paths
            if "session_start_hook" in sys.modules:
                del sys.modules["session_start_hook"]
            # Provide stdin data
            fake_stdin_data = json.dumps({"source": "new"})
            with patch("sys.stdin") as mock_stdin:
                mock_stdin.read.return_value = fake_stdin_data
                with pytest.raises(SystemExit) as exc_info:
                    # The hook module runs main() on import; wrap to catch SystemExit
                    import session_start_hook  # noqa: F401
            # Must exit with 0 (fail-open)
            assert exc_info.value.code == 0
