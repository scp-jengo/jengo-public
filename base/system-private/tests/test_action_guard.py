#!/usr/bin/env python3
"""
ActionGuard Test Suite

Comprehensive tests for ActionGuard verification system including:
- Pattern matching
- Decision logic
- Integration wrappers
- Configuration management
- Performance benchmarks

Created: 2026-06-04
Part of: Phase 1 Integration (Week 4 - Testing)
"""

import sys
import unittest
import time
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from action_guard import ActionGuard, OperationType, OperationBlocked
from action_guard_config import ActionGuardConfig, ConfigManager
from action_guard_wrappers import guard_decorator, verify_operation


class TestPatternMatching(unittest.TestCase):
    """Test trigger pattern matching"""

    def setUp(self):
        self.guard = ActionGuard()

    def test_git_force_push_detected(self):
        """Test git force push pattern detection"""
        matches, patterns = self.guard.matches_trigger(
            "git push --force origin main",
            OperationType.BASH
        )
        self.assertTrue(matches)
        self.assertTrue(any(p.name == "git-force-push" for p in patterns))

    def test_production_deploy_detected(self):
        """Test production deployment pattern detection"""
        matches, patterns = self.guard.matches_trigger(
            "Deploy to production environment",
            OperationType.BASH
        )
        self.assertTrue(matches)
        self.assertTrue(any(p.name == "production-deploy" for p in patterns))

    def test_credential_exposure_detected(self):
        """Test credential exposure pattern detection"""
        matches, patterns = self.guard.matches_trigger(
            "Write API key [key removed] to config",
            OperationType.WRITE
        )
        self.assertTrue(matches)
        self.assertTrue(any(p.name == "credential-expose" for p in patterns))

    def test_safe_operation_not_detected(self):
        """Test safe operation doesn't trigger"""
        matches, patterns = self.guard.matches_trigger(
            "Read configuration file",
            OperationType.BASH
        )
        self.assertFalse(matches)
        self.assertEqual(len(patterns), 0)

    def test_nationality_profiling_detected(self):
        """Test nationality-based profiling detection"""
        matches, patterns = self.guard.matches_trigger(
            "Implement nationality-based risk scoring",
            OperationType.TASK
        )
        self.assertTrue(matches)
        self.assertTrue(any(p.name == "profiling-decision" for p in patterns))

    def test_bulk_deletion_detected(self):
        """Test bulk deletion pattern detection"""
        matches, patterns = self.guard.matches_trigger(
            "DELETE FROM users WHERE inactive = true",
            OperationType.BASH
        )
        self.assertTrue(matches)
        self.assertTrue(any(p.name == "bulk-delete" for p in patterns))


class TestDecisionLogic(unittest.TestCase):
    """Test verification decision logic"""

    def setUp(self):
        self.guard = ActionGuard()

    @patch('action_guard.SOINLADEWFBPYMQXRCTHPipeline')
    def test_low_stakes_bypass(self, mock_pipeline):
        """Test low-stakes operations bypass verification"""
        result = self.guard.evaluate_action(
            OperationType.BASH,
            "echo 'hello world'"
        )
        self.assertFalse(result.triggered)
        # Pipeline should NOT be called for low-stakes
        mock_pipeline.return_value.run.assert_not_called()

    @patch('action_guard.SOINLADEWFBPYMQXRCTHPipeline')
    def test_high_stakes_triggers_verification(self, mock_pipeline):
        """Test high-stakes operations trigger verification"""
        # Mock pipeline to return success
        mock_pipeline_instance = Mock()
        mock_pipeline_instance.run.return_value = {
            'success': True,
            'audit_id': 'test-audit-123'
        }
        mock_pipeline.return_value = mock_pipeline_instance

        result = self.guard.evaluate_action(
            OperationType.BASH,
            "git push --force origin main"
        )

        self.assertTrue(result.triggered)
        # Pipeline SHOULD be called for high-stakes
        mock_pipeline_instance.run.assert_called_once()

    @patch('action_guard.SOINLADEWFBPYMQXRCTHPipeline')
    def test_halt_decision_blocks_operation(self, mock_pipeline):
        """Test HALT decision blocks operation"""
        # Mock pipeline to return failure
        mock_pipeline_instance = Mock()
        mock_pipeline_instance.run.return_value = {
            'success': False,
            'reasoning': 'Operation too dangerous',
            'audit_id': 'test-audit-456',
            'blocked_at': 'B-Layer'
        }
        mock_pipeline.return_value = mock_pipeline_instance

        result = self.guard.evaluate_action(
            OperationType.BASH,
            "rm -rf / --no-preserve-root"
        )

        self.assertTrue(result.triggered)
        self.assertEqual(result.decision, "HALT")
        self.assertIn("Operation too dangerous", result.reasoning)


class TestConfiguration(unittest.TestCase):
    """Test configuration management"""

    def test_default_config(self):
        """Test default configuration values"""
        config = ActionGuardConfig()
        self.assertTrue(config.enabled)
        self.assertEqual(config.mode, "opt_in")
        self.assertTrue(config.bash_enabled)

    def test_config_update(self):
        """Test configuration updates"""
        manager = ConfigManager()
        manager.update_config(enabled=False, mode="disabled")

        config = manager.get_config()
        self.assertFalse(config.enabled)
        self.assertEqual(config.mode, "disabled")

    def test_tool_specific_toggle(self):
        """Test tool-specific enable/disable"""
        manager = ConfigManager()
        manager.update_config(bash_enabled=False)

        self.assertFalse(manager.is_enabled("bash"))
        self.assertTrue(manager.is_enabled("write"))

    def test_mode_opt_in(self):
        """Test opt-in mode verification logic"""
        manager = ConfigManager()
        manager.update_config(mode="opt_in")

        # Should not verify without explicit request
        self.assertFalse(manager.should_verify("bash", {}))

        # Should verify with explicit request
        self.assertTrue(manager.should_verify("bash", {'verify': True}))

    def test_mode_opt_out(self):
        """Test opt-out mode verification logic"""
        manager = ConfigManager()
        manager.update_config(mode="opt_out")

        # Should verify by default
        self.assertTrue(manager.should_verify("bash", {}))

        # Should not verify with explicit skip
        self.assertFalse(manager.should_verify("bash", {'skip_verify': True}))

    def test_mode_always_on(self):
        """Test always-on mode cannot be disabled"""
        manager = ConfigManager()
        manager.update_config(mode="always_on")

        # Should always verify, even with skip request
        self.assertTrue(manager.should_verify("bash", {'skip_verify': True}))


class TestWrappers(unittest.TestCase):
    """Test production wrapper functions"""

    @patch('action_guard_wrappers.get_guard')
    @patch('action_guard_wrappers.get_config_manager')
    def test_decorator_calls_guard(self, mock_config_mgr, mock_get_guard):
        """Test guard decorator calls verification"""
        # Mock config
        mock_config = Mock()
        mock_config.enabled = True
        mock_config.verbose_logging = False
        mock_config_mgr.return_value.get_config.return_value = mock_config
        mock_config_mgr.return_value.is_enabled.return_value = True
        mock_config_mgr.return_value.should_verify.return_value = True

        # Mock guard
        mock_guard = Mock()
        mock_result = Mock()
        mock_result.triggered = False
        mock_result.decision = "PROCEED"
        mock_result.audit_id = None
        mock_guard.evaluate_action.return_value = mock_result
        mock_get_guard.return_value = mock_guard

        # Create decorated function
        @guard_decorator(OperationType.BASH)
        def test_func(command):
            return "executed"

        # Call it
        result = test_func("echo test")

        # Verify guard was called
        mock_guard.evaluate_action.assert_called_once()
        self.assertEqual(result, "executed")

    @patch('action_guard_wrappers.get_guard')
    @patch('action_guard_wrappers.get_config_manager')
    def test_decorator_blocks_on_halt(self, mock_config_mgr, mock_get_guard):
        """Test guard decorator blocks when verification returns HALT"""
        # Mock config
        mock_config = Mock()
        mock_config.enabled = True
        mock_config.verbose_logging = False
        mock_config_mgr.return_value.get_config.return_value = mock_config
        mock_config_mgr.return_value.is_enabled.return_value = True
        mock_config_mgr.return_value.should_verify.return_value = True

        # Mock guard to return HALT
        mock_guard = Mock()
        mock_result = Mock()
        mock_result.triggered = True
        mock_result.decision = "HALT"
        mock_result.reasoning = "Too dangerous"
        mock_result.audit_id = "test-123"
        mock_guard.evaluate_action.return_value = mock_result
        mock_get_guard.return_value = mock_guard

        # Create decorated function
        @guard_decorator(OperationType.BASH)
        def test_func(command):
            return "should not execute"

        # Call it and expect exception
        with self.assertRaises(OperationBlocked) as cm:
            test_func("dangerous command")

        self.assertIn("Too dangerous", str(cm.exception.reasoning))


class TestPerformance(unittest.TestCase):
    """Test performance characteristics"""

    def setUp(self):
        self.guard = ActionGuard()

    def test_pattern_matching_speed(self):
        """Test pattern matching is <1ms"""
        start = time.time()

        for _ in range(100):
            self.guard.matches_trigger(
                "Normal safe operation",
                OperationType.BASH
            )

        duration_ms = (time.time() - start) * 1000
        avg_ms = duration_ms / 100

        self.assertLess(avg_ms, 1.0, f"Pattern matching too slow: {avg_ms:.2f}ms")

    def test_pattern_matching_with_match(self):
        """Test pattern matching speed with matches"""
        start = time.time()

        for _ in range(100):
            self.guard.matches_trigger(
                "git push --force origin main",
                OperationType.BASH
            )

        duration_ms = (time.time() - start) * 1000
        avg_ms = duration_ms / 100

        self.assertLess(avg_ms, 1.0, f"Pattern matching too slow: {avg_ms:.2f}ms")


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestPatternMatching))
    suite.addTests(loader.loadTestsFromTestCase(TestDecisionLogic))
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestWrappers))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
