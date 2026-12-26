"""Agent specification parser - extracts properties from agent specs."""

from typing import List, Dict, Optional
from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class AgentProperty:
    """Single agent behavioral property."""

    name: str
    description: str
    examples: List[str]  # Optional examples demonstrating the property
    constraints: List[str]  # Optional explicit constraints

    def __repr__(self) -> str:
        return f"AgentProperty(name='{self.name}')"


@dataclass
class AgentSpec:
    """Complete agent specification."""

    agent_name: str
    description: str
    properties: List[AgentProperty]
    metadata: Dict[str, str]

    @property
    def num_properties(self) -> int:
        return len(self.properties)

    def __repr__(self) -> str:
        return f"AgentSpec(name='{self.agent_name}', properties={self.num_properties})"


class AgentSpecParser:
    """
    Parses markdown agent specifications to extract properties.

    Expected format:
    ```markdown
    # Agent: [Agent Name]

    [Agent description]

    ## Properties

    ### Property: [Property Name]
    [Property description]

    #### Examples (optional)
    - Example 1
    - Example 2

    #### Constraints (optional)
    - Constraint 1
    - Constraint 2
    ```
    """

    def __init__(self):
        self.agent_pattern = re.compile(r"^#\s+Agent:\s+(.+)$", re.MULTILINE)
        self.property_pattern = re.compile(r"^###\s+Property:\s+(.+)$", re.MULTILINE)
        self.examples_pattern = re.compile(r"^####\s+Examples", re.MULTILINE)
        self.constraints_pattern = re.compile(r"^####\s+Constraints", re.MULTILINE)

    def parse(self, filepath: Path) -> AgentSpec:
        """
        Parse agent specification file.

        Args:
            filepath: Path to agent spec markdown file

        Returns:
            AgentSpec with extracted properties
        """
        if not filepath.exists():
            raise FileNotFoundError(f"Agent spec not found: {filepath}")

        content = filepath.read_text(encoding="utf-8")

        # Extract agent name
        agent_name = self._extract_agent_name(content)

        # Extract agent description
        description = self._extract_description(content)

        # Extract properties
        properties = self._extract_properties(content)

        # Extract metadata
        metadata = self._extract_metadata(content)

        return AgentSpec(
            agent_name=agent_name,
            description=description,
            properties=properties,
            metadata=metadata
        )

    def _extract_agent_name(self, content: str) -> str:
        """Extract agent name from # Agent: header."""
        match = self.agent_pattern.search(content)
        if match:
            return match.group(1).strip()
        return "Unknown Agent"

    def _extract_description(self, content: str) -> str:
        """Extract agent description (text after agent name, before ## Properties)."""
        agent_match = self.agent_pattern.search(content)
        if not agent_match:
            return ""

        desc_start = agent_match.end()

        # Find ## Properties header
        properties_match = re.search(r"^##\s+Properties", content[desc_start:], re.MULTILINE)
        if properties_match:
            desc_end = desc_start + properties_match.start()
        else:
            desc_end = len(content)

        return content[desc_start:desc_end].strip()

    def _extract_properties(self, content: str) -> List[AgentProperty]:
        """Extract all properties from spec."""
        properties = []

        # Find all property headers
        property_matches = list(self.property_pattern.finditer(content))

        for i, match in enumerate(property_matches):
            property_name = match.group(1).strip()
            property_start = match.end()

            # Find property end (next property or end of file)
            if i < len(property_matches) - 1:
                property_end = property_matches[i + 1].start()
            else:
                property_end = len(content)

            property_content = content[property_start:property_end]

            # Extract description, examples, constraints
            description, examples, constraints = self._parse_property_content(property_content)

            properties.append(AgentProperty(
                name=property_name,
                description=description,
                examples=examples,
                constraints=constraints
            ))

        return properties

    def _parse_property_content(self, content: str) -> tuple[str, List[str], List[str]]:
        """Parse property content into description, examples, constraints."""
        # Find Examples section
        examples_match = self.examples_pattern.search(content)
        constraints_match = self.constraints_pattern.search(content)

        # Extract description (everything before first #### header)
        if examples_match:
            desc_end = examples_match.start()
        elif constraints_match:
            desc_end = constraints_match.start()
        else:
            desc_end = len(content)

        description = content[:desc_end].strip()

        # Extract examples
        examples = []
        if examples_match:
            examples_start = examples_match.end()
            if constraints_match:
                examples_end = constraints_match.start()
            else:
                examples_end = len(content)

            examples_text = content[examples_start:examples_end]
            examples = self._extract_list_items(examples_text)

        # Extract constraints
        constraints = []
        if constraints_match:
            constraints_start = constraints_match.end()
            constraints_text = content[constraints_start:]
            constraints = self._extract_list_items(constraints_text)

        return description, examples, constraints

    def _extract_list_items(self, text: str) -> List[str]:
        """Extract list items (- item or * item or 1. item)."""
        items = []
        for line in text.split("\n"):
            line = line.strip()
            # Match bullet lists: "- item" or "* item"
            if line.startswith("-") or line.startswith("*"):
                item = line[1:].strip()
                if item:
                    items.append(item)
            # Match numbered lists: "1. item"
            elif re.match(r"^\d+\.", line):
                item = re.sub(r"^\d+\.\s*", "", line)
                if item:
                    items.append(item)
        return items

    def _extract_metadata(self, content: str) -> Dict[str, str]:
        """Extract YAML frontmatter metadata."""
        metadata = {}

        frontmatter_pattern = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
        match = frontmatter_pattern.match(content)

        if match:
            frontmatter = match.group(1)
            for line in frontmatter.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip()

        return metadata


# Convenience function
def parse_agent_spec(filepath: str | Path) -> AgentSpec:
    """
    Quick helper to parse agent specification.

    Args:
        filepath: Path to agent spec markdown file

    Returns:
        AgentSpec

    Example:
        >>> spec = parse_agent_spec("customer-support-bot.md")
        >>> print(f"Agent: {spec.agent_name}, {spec.num_properties} properties")
    """
    parser = AgentSpecParser()
    return parser.parse(Path(filepath))
