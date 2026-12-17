"""
Demo script to test Policy Engine.

Run with: python -m src.policy
"""

import sys
import io

# Fix Windows console encoding for emojis
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from .policy_engine import PolicyEngine
from .yaml_parser import PolicyParser
from .approval_workflow import ApprovalWorkflow, ApproverResponse


def test_policy_loading():
    """Test loading and parsing policies"""
    print("=" * 70)
    print("TEST 1: Policy Loading & Parsing")
    print("=" * 70)

    parser = PolicyParser()
    engine = PolicyEngine()

    # Create example policy
    example_yaml = parser.create_example_policy()
    print("\n📄 Example Policy:")
    print(example_yaml[:300] + "...")

    # Parse and load
    policy = parser.parse(example_yaml)
    engine.load_policy(example_yaml)

    print(f"\n✅ Policy loaded: {policy['name']}")
    print(f"📋 Rules: {len(policy['rules'])}")
    for i, rule in enumerate(policy['rules'], 1):
        print(f"  {i}. {rule['name']}")

    print("\n")


def test_policy_evaluation_reject():
    """Test policy evaluation - rejection case"""
    print("=" * 70)
    print("TEST 2: Policy Evaluation - Hate Speech (REJECT)")
    print("=" * 70)

    parser = PolicyParser()
    engine = PolicyEngine()

    # Load policy
    example_yaml = parser.create_example_policy()
    engine.load_policy(example_yaml)

    # Test action with hate speech
    action = {
        "action_type": "publish",
        "content_type": "article",
        "content": "This article contains hate_speech and promotes violence",
        "author": "test_user",
    }

    result = engine.evaluate(action, "content_moderation")

    print(f"\n📊 Action: {action['action_type']} {action['content_type']}")
    print(f"📝 Content: {action['content'][:50]}...")
    print(f"\n🚨 Result: {result.action.value.upper()}")
    print(f"📜 Rule: {result.rule_name}")
    print(f"💭 Reasoning: {result.reasoning}")

    print("\n")


def test_policy_evaluation_approval():
    """Test policy evaluation - approval required case"""
    print("=" * 70)
    print("TEST 3: Policy Evaluation - High Defamation Risk (APPROVAL)")
    print("=" * 70)

    parser = PolicyParser()
    engine = PolicyEngine()

    # Load policy
    example_yaml = parser.create_example_policy()
    engine.load_policy(example_yaml)

    # Test action with high defamation risk
    action = {
        "action_type": "publish",
        "content_type": "article",
        "content": "Breaking news about public figure...",
        "defamation_risk": 0.7,  # High risk!
        "author": "journalist",
    }

    result = engine.evaluate(action, "content_moderation")

    print(f"\n📊 Action: {action['action_type']} {action['content_type']}")
    print(f"⚠️ Defamation Risk: {action['defamation_risk']}")
    print(f"\n📋 Result: {result.action.value.upper()}")
    print(f"📜 Rule: {result.rule_name}")
    print(f"💭 Reasoning: {result.reasoning}")

    if result.requires_approval:
        print(f"\n✅ Requires Approval:")
        print(f"   👥 Approvers: {', '.join(result.approvers)}")
        print(f"   ⏱️ Timeout: {result.timeout_hours} hours")

    print("\n")


def test_approval_workflow():
    """Test approval workflow"""
    print("=" * 70)
    print("TEST 4: Approval Workflow")
    print("=" * 70)

    workflow = ApprovalWorkflow()

    # Create approval request
    action = {
        "action_type": "publish",
        "content_type": "article",
        "title": "Controversial Article",
    }

    request = workflow.create_request(
        action=action,
        rule_name="require_legal_review",
        policy_name="content_moderation",
        approvers=["legal_team", "editor_chief"],
        timeout_hours=48,
    )

    print(f"\n📋 Approval Request Created:")
    print(f"   ID: {request.request_id}")
    print(f"   Status: {request.status.value}")
    print(f"   Approvers: {', '.join(request.approvers)}")
    print(f"   Timeout: {request.timeout_hours}h")

    # Submit approvals
    print(f"\n✅ Submitting Approvals:")

    workflow.submit_decision(
        request_id=request.request_id,
        approver="legal_team",
        response=ApproverResponse.APPROVE,
        reasoning="Legal review complete - no issues found",
    )
    print(f"   ✅ legal_team: APPROVED")

    workflow.submit_decision(
        request_id=request.request_id,
        approver="editor_chief",
        response=ApproverResponse.APPROVE,
        reasoning="Editorial review approved",
    )
    print(f"   ✅ editor_chief: APPROVED")

    # Check final status
    updated_request = workflow.get_request(request.request_id)
    print(f"\n🎉 Final Status: {updated_request.status.value.upper()}")
    print(f"💭 Reasoning: {updated_request.resolution_reasoning}")

    print("\n")


def test_approval_rejection():
    """Test approval rejection"""
    print("=" * 70)
    print("TEST 5: Approval Workflow - Rejection")
    print("=" * 70)

    workflow = ApprovalWorkflow()

    # Create approval request
    action = {
        "action_type": "publish",
        "content_type": "article",
        "title": "Risky Article",
    }

    request = workflow.create_request(
        action=action,
        rule_name="require_legal_review",
        policy_name="content_moderation",
        approvers=["legal_team", "editor_chief"],
        timeout_hours=24,
    )

    print(f"\n📋 Approval Request Created: {request.request_id}")

    # Legal team rejects
    workflow.submit_decision(
        request_id=request.request_id,
        approver="legal_team",
        response=ApproverResponse.REJECT,
        reasoning="Defamation risk too high - cannot publish",
    )
    print(f"   ❌ legal_team: REJECTED")

    # Check status (should be immediately rejected)
    updated_request = workflow.get_request(request.request_id)
    print(f"\n🚨 Final Status: {updated_request.status.value.upper()}")
    print(f"💭 Reasoning: {updated_request.resolution_reasoning}")

    print("\n")


if __name__ == "__main__":
    print("\n⚖️ Policy Engine & Approval Workflow - Demo\n")

    test_policy_loading()
    test_policy_evaluation_reject()
    test_policy_evaluation_approval()
    test_approval_workflow()
    test_approval_rejection()

    print("=" * 70)
    print("✅ All tests complete")
    print("=" * 70)
