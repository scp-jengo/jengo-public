"""
YAML Policy Parser

Validates and parses YAML policy files.

Policy schema:
```yaml
name: string (required)
description: string
version: string
rules:
  - name: string
    trigger:
      action_type: string
      content_type: list[string]
      content_contains: list[string]
    conditions: list[dict|string]
    actions: list[string|dict]
```
"""

from typing import Dict, Any, List, Optional
import yaml


class PolicyParseError(Exception):
    """Raised when policy parsing fails"""
    pass


class PolicyParser:
    """
    YAML policy parser with validation.

    Validates policy structure and returns parsed policy dict.
    """

    REQUIRED_FIELDS = ["name", "rules"]
    OPTIONAL_FIELDS = ["description", "version", "metadata"]

    def parse(self, policy_yaml: str) -> Dict[str, Any]:
        """
        Parse and validate YAML policy.

        Args:
            policy_yaml: YAML string

        Returns:
            Parsed policy dict

        Raises:
            PolicyParseError: If policy is invalid
        """
        try:
            policy = yaml.safe_load(policy_yaml)
        except yaml.YAMLError as e:
            raise PolicyParseError(f"Invalid YAML: {e}")

        # Validate policy structure
        self._validate_policy(policy)

        return policy

    def parse_file(self, filepath: str) -> Dict[str, Any]:
        """
        Parse policy from file.

        Args:
            filepath: Path to YAML file

        Returns:
            Parsed policy dict

        Raises:
            PolicyParseError: If policy is invalid
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                policy_yaml = f.read()
        except IOError as e:
            raise PolicyParseError(f"Cannot read file {filepath}: {e}")

        return self.parse(policy_yaml)

    def _validate_policy(self, policy: Any) -> None:
        """Validate policy structure"""
        if not isinstance(policy, dict):
            raise PolicyParseError("Policy must be a dictionary")

        # Check required fields
        for field in self.REQUIRED_FIELDS:
            if field not in policy:
                raise PolicyParseError(f"Missing required field: {field}")

        # Validate name
        name = policy.get("name")
        if not isinstance(name, str) or not name.strip():
            raise PolicyParseError("Policy name must be a non-empty string")

        # Validate rules
        rules = policy.get("rules")
        if not isinstance(rules, list):
            raise PolicyParseError("Rules must be a list")

        if len(rules) == 0:
            raise PolicyParseError("Policy must have at least one rule")

        # Validate each rule
        for i, rule in enumerate(rules):
            self._validate_rule(rule, i)

    def _validate_rule(self, rule: Any, index: int) -> None:
        """Validate a single rule"""
        if not isinstance(rule, dict):
            raise PolicyParseError(f"Rule {index} must be a dictionary")

        # Rule should have name (optional but recommended)
        rule_name = rule.get("name", f"rule_{index}")

        # Rule should have trigger or actions
        if "trigger" not in rule and "actions" not in rule:
            raise PolicyParseError(
                f"Rule '{rule_name}' must have at least trigger or actions"
            )

        # Validate trigger if present
        if "trigger" in rule:
            trigger = rule["trigger"]
            if not isinstance(trigger, dict):
                raise PolicyParseError(f"Rule '{rule_name}' trigger must be a dictionary")

        # Validate conditions if present
        if "conditions" in rule:
            conditions = rule["conditions"]
            if not isinstance(conditions, list):
                raise PolicyParseError(f"Rule '{rule_name}' conditions must be a list")

        # Validate actions if present
        if "actions" in rule:
            actions = rule["actions"]
            if not isinstance(actions, list):
                raise PolicyParseError(f"Rule '{rule_name}' actions must be a list")

            if len(actions) == 0:
                raise PolicyParseError(f"Rule '{rule_name}' actions list cannot be empty")

    def validate_file(self, filepath: str) -> tuple[bool, Optional[str]]:
        """
        Validate policy file without loading.

        Args:
            filepath: Path to YAML file

        Returns:
            Tuple of (valid: bool, error_message: Optional[str])
        """
        try:
            self.parse_file(filepath)
            return (True, None)
        except PolicyParseError as e:
            return (False, str(e))

    @staticmethod
    def create_example_policy() -> str:
        """
        Create an example policy YAML.

        Returns:
            Example policy as YAML string
        """
        example = """name: content_moderation
description: Content moderation policy for publishing system
version: 1.0.0

rules:
  - name: require_legal_review
    trigger:
      action_type: publish
      content_type: [article, post, press_release]
    conditions:
      - defamation_risk > 0.3
    actions:
      - require_approval:
          approvers: [legal_team]
          timeout: 48h

  - name: block_hate_speech
    trigger:
      content_contains: [hate_speech, violence, harassment]
    actions:
      - reject
      - notify: moderation_team

  - name: warn_on_controversy
    trigger:
      action_type: publish
    conditions:
      - controversy_level: high
    actions:
      - warn: "High controversy content - proceed with caution"

  - name: require_fact_check
    trigger:
      action_type: publish
      content_type: [news_article]
    conditions:
      - claim_count > 3
      - verification_status: unverified
    actions:
      - require_approval:
          approvers: [fact_check_team]
          timeout: 24h
"""
        return example
