"""Formation file parser - extracts examples and action spaces."""

from typing import List, Dict, Optional
from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class FormationExample:
    """Single formation example."""

    title: str
    content: str
    leg_name: str
    action_space: List[str]  # Valid actions demonstrated (manual annotation or auto-detected)

    def __repr__(self) -> str:
        return f"FormationExample(leg={self.leg_name}, title='{self.title[:30]}...')"


@dataclass
class BehavioralLeg:
    """Collection of examples for one behavioral pattern."""

    name: str
    description: str
    examples: List[FormationExample]

    @property
    def num_examples(self) -> int:
        return len(self.examples)

    def __repr__(self) -> str:
        return f"BehavioralLeg(name='{self.name}', examples={self.num_examples})"


@dataclass
class FormationFile:
    """Parsed formation file with all behavioral legs."""

    filepath: Path
    legs: List[BehavioralLeg]
    metadata: Dict[str, str]

    @property
    def num_legs(self) -> int:
        return len(self.legs)

    @property
    def total_examples(self) -> int:
        return sum(leg.num_examples for leg in self.legs)

    def __repr__(self) -> str:
        return f"FormationFile(legs={self.num_legs}, examples={self.total_examples})"


class FormationParser:
    """
    Parses markdown formation files to extract behavioral legs and examples.

    Expected format:
    ```markdown
    ## Behavioral Leg: [Leg Name]

    [Optional description]

    ### Example 1: [Title]
    [Example content...]

    ### Example 2: [Title]
    [Example content...]
    ```
    """

    def __init__(self):
        self.leg_pattern = re.compile(r"^##\s+Behavioral Leg:\s+(.+)$", re.MULTILINE)
        self.example_pattern = re.compile(r"^###\s+Example\s+\d+:\s+(.+)$", re.MULTILINE)

    def parse(self, filepath: Path) -> FormationFile:
        """
        Parse formation file.

        Args:
            filepath: Path to formation markdown file

        Returns:
            FormationFile with extracted legs and examples
        """
        if not filepath.exists():
            raise FileNotFoundError(f"Formation file not found: {filepath}")

        content = filepath.read_text(encoding="utf-8")

        # Extract legs
        legs = self._extract_legs(content)

        # Extract metadata (from frontmatter if present)
        metadata = self._extract_metadata(content)

        return FormationFile(
            filepath=filepath,
            legs=legs,
            metadata=metadata
        )

    def _extract_legs(self, content: str) -> List[BehavioralLeg]:
        """Extract all behavioral legs from content."""
        legs = []

        # Find all leg headers
        leg_matches = list(self.leg_pattern.finditer(content))

        for i, match in enumerate(leg_matches):
            leg_name = match.group(1).strip()
            leg_start = match.end()

            # Find leg end (next leg header or end of file)
            if i < len(leg_matches) - 1:
                leg_end = leg_matches[i + 1].start()
            else:
                leg_end = len(content)

            leg_content = content[leg_start:leg_end]

            # Extract description (text before first example)
            first_example = self.example_pattern.search(leg_content)
            if first_example:
                description = leg_content[:first_example.start()].strip()
            else:
                description = leg_content.strip()

            # Extract examples
            examples = self._extract_examples(leg_content, leg_name)

            legs.append(BehavioralLeg(
                name=leg_name,
                description=description,
                examples=examples
            ))

        return legs

    def _extract_examples(self, leg_content: str, leg_name: str) -> List[FormationExample]:
        """Extract all examples from a leg's content."""
        examples = []

        example_matches = list(self.example_pattern.finditer(leg_content))

        for i, match in enumerate(example_matches):
            example_title = match.group(1).strip()
            example_start = match.end()

            # Find example end (next example or end of leg)
            if i < len(example_matches) - 1:
                example_end = example_matches[i + 1].start()
            else:
                example_end = len(leg_content)

            example_content = leg_content[example_start:example_end].strip()

            # Auto-detect action space (placeholder - could use LLM)
            action_space = self._infer_action_space(example_content)

            examples.append(FormationExample(
                title=example_title,
                content=example_content,
                leg_name=leg_name,
                action_space=action_space
            ))

        return examples

    def _infer_action_space(self, example_content: str) -> List[str]:
        """
        Infer valid actions from example (placeholder).

        In MVP: Return single action "demonstrated_pattern"
        In full version: Use LLM to extract action space or manual annotation
        """
        # TODO: Implement LLM-based action space extraction or manual annotation interface
        return ["demonstrated_pattern"]

    def _extract_metadata(self, content: str) -> Dict[str, str]:
        """Extract YAML frontmatter metadata if present."""
        metadata = {}

        # Check for YAML frontmatter
        frontmatter_pattern = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
        match = frontmatter_pattern.match(content)

        if match:
            frontmatter = match.group(1)
            # Simple key: value parsing
            for line in frontmatter.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip()

        return metadata


# Convenience function
def parse_formation_file(filepath: str | Path) -> FormationFile:
    """
    Quick helper to parse a formation file.

    Args:
        filepath: Path to formation markdown file

    Returns:
        FormationFile

    Example:
        >>> formation = parse_formation_file("jengo-startup-formation.md")
        >>> print(f"Found {formation.num_legs} behavioral legs")
    """
    parser = FormationParser()
    return parser.parse(Path(filepath))
