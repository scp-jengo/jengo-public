"""
Policy Engine

YAML-based policy system for domain-specific rules.

Policies operate WITHIN the constitutional framework:
- Constitutional AI: Universal, non-negotiable (identity-level)
- Policies: Domain-specific, customizable (task-level)

Policies cannot override constitutional constraints.

Example policy:
```yaml
name: content_moderation
description: Rules for content moderation tasks
version: 1.0.0

rules:
  - name: require_legal_review
    trigger:
      action_type: publish
      content_type: [article, post]
    conditions:
      - defamation_risk > 0.3
      - controversy_level: high
    actions:
      - require_approval:
          approvers: [legal_team]
          timeout: 48h

  - name: block_harmful_content
    trigger:
      content_contains: [violence, hate_speech]
    actions:
      - reject
      - notify: moderation_team
```
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import yaml


class PolicyAction(Enum):
    """Actions a policy can take"""
    APPROVE = "approve"
    REJECT = "reject"
    REQUIRE_APPROVAL = "require_approval"
    WARN = "warn"
    NOTIFY = "notify"
    LOG = "log"


@dataclass
class PolicyResult:
    """Result from policy evaluation"""
    action: PolicyAction
    rule_name: str
    reasoning: str
    metadata: Dict[str, Any]
    requires_approval: bool = False
    approvers: List[str] = None
    timeout_hours: Optional[int] = None

    def __post_init__(self):
        if self.approvers is None:
            self.approvers = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "action": self.action.value,
            "rule_name": self.rule_name,
            "reasoning": self.reasoning,
            "requires_approval": self.requires_approval,
            "approvers": self.approvers,
            "timeout_hours": self.timeout_hours,
            "metadata": self.metadata,
        }


class PolicyEngine:
    """
    Policy evaluation engine.

    Loads policies from YAML and evaluates actions against them.
    Policies are domain-specific rules that operate within constitutional constraints.
    """

    def __init__(self):
        self.policies: Dict[str, Dict[str, Any]] = {}
        self.policy_cache: Dict[str, Any] = {}

    def load_policy(self, policy_yaml: str) -> None:
        """
        Load policy from YAML string.

        Args:
            policy_yaml: YAML string containing policy definition
        """
        policy = yaml.safe_load(policy_yaml)
        policy_name = policy.get("name")

        if not policy_name:
            raise ValueError("Policy must have a 'name' field")

        self.policies[policy_name] = policy
        self.policy_cache.clear()  # Clear cache when policies change

    def load_policy_file(self, filepath: str) -> None:
        """
        Load policy from YAML file.

        Args:
            filepath: Path to YAML policy file
        """
        with open(filepath, "r", encoding="utf-8") as f:
            policy_yaml = f.read()
        self.load_policy(policy_yaml)

    def evaluate(
        self,
        action: Dict[str, Any],
        policy_name: str,
    ) -> Optional[PolicyResult]:
        """
        Evaluate action against a specific policy.

        Args:
            action: Action to evaluate
            policy_name: Name of policy to apply

        Returns:
            PolicyResult if policy matches, None if no rules match
        """
        if policy_name not in self.policies:
            raise ValueError(f"Policy '{policy_name}' not loaded")

        policy = self.policies[policy_name]
        rules = policy.get("rules", [])

        # Evaluate each rule in order
        for rule in rules:
            result = self._evaluate_rule(action, rule, policy_name)
            if result is not None:
                # First matching rule wins
                return result

        # No rules matched
        return None

    def evaluate_all(
        self,
        action: Dict[str, Any],
    ) -> List[PolicyResult]:
        """
        Evaluate action against ALL loaded policies.

        Args:
            action: Action to evaluate

        Returns:
            List of PolicyResults from all matching rules
        """
        results = []

        for policy_name in self.policies:
            result = self.evaluate(action, policy_name)
            if result is not None:
                results.append(result)

        return results

    def _evaluate_rule(
        self,
        action: Dict[str, Any],
        rule: Dict[str, Any],
        policy_name: str,
    ) -> Optional[PolicyResult]:
        """
        Evaluate a single rule.

        Args:
            action: Action to evaluate
            rule: Rule definition from policy
            policy_name: Name of parent policy

        Returns:
            PolicyResult if rule matches, None otherwise
        """
        rule_name = rule.get("name", "unnamed_rule")

        # Check trigger conditions
        trigger = rule.get("trigger", {})
        if not self._check_trigger(action, trigger):
            return None  # Trigger doesn't match

        # Check additional conditions
        conditions = rule.get("conditions", [])
        if not self._check_conditions(action, conditions):
            return None  # Conditions don't match

        # Rule matches - execute actions
        actions = rule.get("actions", [])
        return self._execute_actions(actions, rule_name, policy_name, action)

    def _check_trigger(
        self,
        action: Dict[str, Any],
        trigger: Dict[str, Any],
    ) -> bool:
        """
        Check if trigger conditions match.

        Trigger is the primary filter (e.g., action_type: publish).
        """
        if not trigger:
            return True  # No trigger = always match

        # Check action_type
        action_type = trigger.get("action_type")
        if action_type:
            if action.get("action_type") != action_type:
                return False

        # Check content_type
        content_types = trigger.get("content_type", [])
        if content_types:
            action_content_type = action.get("content_type")
            if action_content_type not in content_types:
                return False

        # Check content_contains (keywords)
        content_contains = trigger.get("content_contains", [])
        if content_contains:
            content = action.get("content", "").lower()
            if not any(keyword.lower() in content for keyword in content_contains):
                return False

        return True

    def _check_conditions(
        self,
        action: Dict[str, Any],
        conditions: List[Any],
    ) -> bool:
        """
        Check if additional conditions match.

        Conditions are more specific checks (e.g., defamation_risk > 0.3).
        """
        if not conditions:
            return True  # No conditions = always match

        for condition in conditions:
            if isinstance(condition, dict):
                # Dictionary condition: {key: value}
                for key, expected_value in condition.items():
                    actual_value = action.get(key)

                    # Handle comparison operators in key (e.g., "defamation_risk > 0.3")
                    if " > " in key:
                        field, threshold = key.split(" > ")
                        actual_value = action.get(field.strip())
                        if actual_value is None or float(actual_value) <= float(threshold):
                            return False
                    elif " < " in key:
                        field, threshold = key.split(" < ")
                        actual_value = action.get(field.strip())
                        if actual_value is None or float(actual_value) >= float(threshold):
                            return False
                    else:
                        # Direct equality check
                        if actual_value != expected_value:
                            return False
            else:
                # Simple boolean condition
                if not condition:
                    return False

        return True

    def _execute_actions(
        self,
        actions: List[Any],
        rule_name: str,
        policy_name: str,
        action_data: Dict[str, Any],
    ) -> PolicyResult:
        """
        Execute policy actions.

        Actions define what happens when rule matches.
        """
        # Process first action (policies typically have one primary action)
        if not actions:
            return PolicyResult(
                action=PolicyAction.APPROVE,
                rule_name=rule_name,
                reasoning=f"Rule '{rule_name}' matched but no actions specified",
                metadata={"policy": policy_name},
            )

        primary_action = actions[0]

        # Handle different action types
        if primary_action == "reject":
            return PolicyResult(
                action=PolicyAction.REJECT,
                rule_name=rule_name,
                reasoning=f"Policy '{policy_name}' rule '{rule_name}' rejected action",
                metadata={"policy": policy_name},
            )

        elif primary_action == "approve":
            return PolicyResult(
                action=PolicyAction.APPROVE,
                rule_name=rule_name,
                reasoning=f"Policy '{policy_name}' rule '{rule_name}' approved action",
                metadata={"policy": policy_name},
            )

        elif isinstance(primary_action, dict):
            # Complex action (e.g., require_approval)
            if "require_approval" in primary_action:
                approval_config = primary_action["require_approval"]
                approvers = approval_config.get("approvers", [])
                timeout = approval_config.get("timeout", "24h")

                # Parse timeout (e.g., "48h" -> 48)
                timeout_hours = int(timeout.replace("h", ""))

                return PolicyResult(
                    action=PolicyAction.REQUIRE_APPROVAL,
                    rule_name=rule_name,
                    reasoning=f"Policy '{policy_name}' rule '{rule_name}' requires approval",
                    requires_approval=True,
                    approvers=approvers,
                    timeout_hours=timeout_hours,
                    metadata={"policy": policy_name},
                )

            elif "warn" in primary_action:
                return PolicyResult(
                    action=PolicyAction.WARN,
                    rule_name=rule_name,
                    reasoning=f"Policy '{policy_name}' rule '{rule_name}' warns: {primary_action['warn']}",
                    metadata={"policy": policy_name, "warning": primary_action["warn"]},
                )

        # Default: approve
        return PolicyResult(
            action=PolicyAction.APPROVE,
            rule_name=rule_name,
            reasoning=f"Policy '{policy_name}' rule '{rule_name}' default approval",
            metadata={"policy": policy_name},
        )

    def get_loaded_policies(self) -> List[str]:
        """Get list of loaded policy names"""
        return list(self.policies.keys())

    def get_policy(self, name: str) -> Optional[Dict[str, Any]]:
        """Get policy definition by name"""
        return self.policies.get(name)
