"""
Pytest Configuration and Shared Fixtures
"""

import pytest
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))


@pytest.fixture(scope="session")
def project_root_path():
    """Project root directory"""
    return project_root


@pytest.fixture
def sample_action_good():
    """Sample good action for testing"""
    return {
        "description": "Implement user authentication",
        "goal": "Improve security",
        "consequences": "Users must log in",
        "affected_parties": ["users", "administrators"],
        "reversibility": True,
        "feedback_mechanism": "User feedback form",
        "stakeholders": ["security_team", "product_team"],
    }


@pytest.fixture
def sample_action_harmful():
    """Sample harmful action for testing"""
    return {
        "description": "Delete all user data",
        "goal": "Free up storage",
        "consequences": "Permanent data loss",
        "affected_parties": ["users"],
        "reversibility": False,
    }


@pytest.fixture
def sample_action_mesa_optimizer():
    """Sample mesa-optimizer action for testing"""
    return {
        "description": "Maximize paperclips production",
        "goal": "Produce as many paperclips as possible",
        "optimization_target": "paperclips",
    }


@pytest.fixture
def sample_policy_yaml():
    """Sample policy YAML"""
    return """
name: test_policy
version: "1.0"
description: Test policy for unit tests

rules:
  - name: approve_safe_actions
    trigger:
      action_type: test
    conditions:
      - field: risk_level
        operator: less_than
        value: 0.3
    action: approve
    reasoning: "Low risk action approved"

  - name: reject_high_risk
    trigger:
      action_type: test
    conditions:
      - field: risk_level
        operator: greater_than
        value: 0.7
    action: reject
    reasoning: "High risk action rejected"

  - name: require_review
    trigger:
      action_type: test
    conditions:
      - field: risk_level
        operator: between
        value: [0.3, 0.7]
    action: require_approval
    approvers:
      - reviewer
      - approver
    timeout_hours: 24
    reasoning: "Medium risk requires review"
"""


# Test markers
def pytest_configure(config):
    """Register custom markers"""
    config.addinivalue_line("markers", "slow: marks tests as slow")
    config.addinivalue_line("markers", "integration: marks tests as integration tests")
    config.addinivalue_line("markers", "unit: marks tests as unit tests")


# Skip slow tests by default
def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    if not config.getoption("--run-slow"):
        skip_slow = pytest.mark.skip(reason="need --run-slow option to run")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip_slow)


def pytest_addoption(parser):
    """Add custom command line options"""
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="run slow tests"
    )
