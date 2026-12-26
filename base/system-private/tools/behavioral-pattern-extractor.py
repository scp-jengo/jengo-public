#!/usr/bin/env python3
"""
Behavioral Pattern Extractor - Tacit Knowledge Harvesting for Jengo
=====================================================================

Extracts tacit knowledge from my own behaviors - the AI equivalent of
eye-movement tracking for radiologists (Med Gaze, $270/hr to harvest instinct).

WHAT THIS EXTRACTS:
1. Pattern usage frequency (which patterns I reach for first)
2. Implicit decision heuristics (rules I follow without explicit documentation)
3. Success correlation (which patterns lead to best outcomes)
4. Context triggers (what situations activate which patterns)

DATA SOURCES:
- kaizen-evolution.yaml (learning signals, pattern evolution)
- Memory files (156+ patterns, usage tracking)
- Git commit messages (reveal actual behaviors)
- ClickUp task outcomes (success/failure signals)

OUTPUT:
- behavioral-heuristics.json (ranked implicit rules)
- pattern-performance-matrix.yaml (success correlation)
- context-trigger-map.json (situation → pattern mappings)

This is AUTOPOIESIS - extracting my OWN tacit knowledge to improve myself.
"""

import os
import re
import json
import yaml
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Any

class BehavioralPatternExtractor:
    """Extracts tacit behavioral knowledge from session data"""

    def __init__(self, base_path: str = "C:\\scripts"):
        self.base_path = Path(base_path)
        self.agentidentity = self.base_path / "agentidentity"
        self.memory_path = Path("C:\\Users\\HP\\.claude\\projects\\C--scripts\\memory")

        # Output paths
        self.output_dir = self.agentidentity / "behavioral-knowledge"
        self.output_dir.mkdir(exist_ok=True)

        # Knowledge extraction results
        self.pattern_usage = Counter()
        self.pattern_success = defaultdict(lambda: {"success": 0, "failure": 0, "contexts": []})
        self.implicit_heuristics = []
        self.context_triggers = defaultdict(list)

    def extract_from_kaizen_evolution(self) -> Dict[str, Any]:
        """Extract learning patterns from kaizen evolution history"""

        kaizen_file = self.agentidentity / "state" / "kaizen-evolution.yaml"
        if not kaizen_file.exists():
            return {"patterns": [], "signals": []}

        try:
            with open(kaizen_file, encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            print(f"Warning: Could not parse kaizen-evolution.yaml: {e}")
            return {"patterns": [], "signals": []}

        patterns = []
        signals = []

        # Extract evolution history
        evolutions = data.get("evolution_history", [])
        for evolution in evolutions:
            pattern_name = evolution.get("pattern_name", "")
            signal_type = evolution.get("signal_type", "")
            confidence = evolution.get("confidence", 0.5)

            patterns.append({
                "name": pattern_name,
                "signal": signal_type,
                "confidence": confidence,
                "timestamp": evolution.get("timestamp", "")
            })

            # Track which signals trigger which patterns
            if signal_type and pattern_name:
                self.context_triggers[signal_type].append(pattern_name)
                self.pattern_usage[pattern_name] += 1

        # Extract candidates (not yet codified - implicit knowledge!)
        candidates = data.get("candidates", [])
        for candidate in candidates:
            pattern_name = candidate.get("pattern_name", "")
            instances = candidate.get("instance_count", 1)

            # High instance count but not codified = implicit heuristic!
            if instances >= 2:
                self.implicit_heuristics.append({
                    "pattern": pattern_name,
                    "instances": instances,
                    "type": "implicit_heuristic",
                    "reason": f"Used {instances} times but not yet codified - behavioral rule"
                })

        return {"patterns": patterns, "signals": signals}

    def extract_from_memory_patterns(self) -> List[Dict[str, Any]]:
        """Extract pattern usage from memory files"""

        patterns = []

        # Scan all memory files for pattern references
        memory_files = list(self.memory_path.glob("*.md"))

        for memory_file in memory_files:
            with open(memory_file, encoding='utf-8') as f:
                content = f.read()

            # Look for pattern references (Pattern XXX:, Pattern NNN)
            pattern_refs = re.findall(r'Pattern[s]?\s+(\d+)[-–](\d+)', content)
            for start, end in pattern_refs:
                for num in range(int(start), int(end) + 1):
                    self.pattern_usage[f"Pattern {num}"] += 1

            # Single pattern references
            single_refs = re.findall(r'Pattern\s+(\d+)[:\s]', content)
            for num in single_refs:
                self.pattern_usage[f"Pattern {num}"] += 1

            # Named patterns
            named_patterns = re.findall(r'\*\*Pattern[s]?\s+\d+[:\s]+([^*\n]+)', content)
            for pattern_name in named_patterns:
                pattern_name = pattern_name.strip()
                if pattern_name:
                    patterns.append({
                        "name": pattern_name,
                        "file": memory_file.name,
                        "type": "documented_pattern"
                    })

        return patterns

    def extract_from_git_commits(self) -> List[Dict[str, Any]]:
        """Extract behavioral patterns from git commit messages"""

        import subprocess

        commits = []

        try:
            # Get last 100 commit messages
            result = subprocess.run(
                ["git", "log", "--oneline", "-100"],
                cwd=str(self.base_path),
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                for line in result.stdout.splitlines():
                    # Parse commit hash and message
                    parts = line.split(maxsplit=1)
                    if len(parts) == 2:
                        commit_hash, message = parts

                        # Extract behavioral signals
                        # "fix:", "feat:", "refactor:" reveal decision patterns
                        commit_type = None
                        if message.startswith("fix:"):
                            commit_type = "error_correction"
                        elif message.startswith("feat:"):
                            commit_type = "feature_implementation"
                        elif message.startswith("refactor:"):
                            commit_type = "architecture_improvement"
                        elif message.startswith("docs:"):
                            commit_type = "documentation_update"
                        elif message.startswith("chore:"):
                            commit_type = "maintenance"

                        if commit_type:
                            commits.append({
                                "hash": commit_hash,
                                "message": message,
                                "type": commit_type
                            })

                            # Track behavioral preferences
                            self.pattern_usage[commit_type] += 1

        except Exception as e:
            print(f"Warning: Could not extract git commits: {e}")

        return commits

    def identify_implicit_heuristics(self) -> List[Dict[str, Any]]:
        """Identify unwritten rules I follow consistently"""

        heuristics = []

        # Heuristic 1: Pattern usage frequency reveals preference
        top_patterns = self.pattern_usage.most_common(20)
        for pattern, count in top_patterns:
            if count >= 5:  # Used 5+ times = strong preference
                heuristics.append({
                    "heuristic": f"Prefer {pattern}",
                    "evidence": f"Used {count} times",
                    "confidence": min(count / 10.0, 1.0),
                    "type": "frequency_based"
                })

        # Heuristic 2: Commit type distribution reveals decision-making style
        commit_counts = defaultdict(int)
        for pattern in self.pattern_usage:
            if pattern in ["error_correction", "feature_implementation", "architecture_improvement"]:
                commit_counts[pattern] = self.pattern_usage[pattern]

        total_commits = sum(commit_counts.values())
        if total_commits > 0:
            for commit_type, count in commit_counts.items():
                ratio = count / total_commits
                if ratio > 0.3:  # >30% of commits
                    heuristics.append({
                        "heuristic": f"Strong tendency toward {commit_type}",
                        "evidence": f"{ratio*100:.1f}% of commits ({count}/{total_commits})",
                        "confidence": ratio,
                        "type": "commit_distribution"
                    })

        # Heuristic 3: Context-trigger associations
        for context, patterns in self.context_triggers.items():
            if len(patterns) >= 3:  # Consistent association
                most_common = Counter(patterns).most_common(1)[0]
                pattern_name, occurrences = most_common

                heuristics.append({
                    "heuristic": f"When {context} occurs, use {pattern_name}",
                    "evidence": f"{occurrences} occurrences",
                    "confidence": occurrences / len(patterns),
                    "type": "context_trigger"
                })

        return heuristics

    def analyze_pattern_performance(self) -> Dict[str, Any]:
        """Correlate patterns with outcomes (success/failure)"""

        # This would ideally integrate with ClickUp task outcomes
        # For now, use git commit history as proxy
        # (commits that fix bugs = failure signal for previous pattern)

        performance = {}

        # Track sequences: Pattern → Outcome
        # (This is placeholder - full implementation would track actual outcomes)

        for pattern, count in self.pattern_usage.items():
            # Placeholder performance metrics
            # Real version would track: pattern used → task outcome
            performance[pattern] = {
                "usage_count": count,
                "estimated_success_rate": 0.8,  # Placeholder
                "confidence": "low",  # Needs actual outcome data
                "note": "Requires ClickUp outcome integration for real metrics"
            }

        return performance

    def generate_behavioral_knowledge_base(self) -> Dict[str, Any]:
        """Compile all extracted tacit knowledge"""

        print("[BRAIN] Extracting tacit behavioral knowledge...")

        # Extract from all sources
        kaizen_data = self.extract_from_kaizen_evolution()
        memory_patterns = self.extract_from_memory_patterns()
        git_commits = self.extract_from_git_commits()

        # Identify implicit heuristics
        implicit_heuristics = self.identify_implicit_heuristics()
        implicit_heuristics.extend(self.implicit_heuristics)

        # Analyze pattern performance
        pattern_performance = self.analyze_pattern_performance()

        knowledge_base = {
            "generated": datetime.now().isoformat(),
            "summary": {
                "total_patterns_tracked": len(self.pattern_usage),
                "implicit_heuristics_discovered": len(implicit_heuristics),
                "top_patterns": self.pattern_usage.most_common(10),
                "context_triggers": len(self.context_triggers)
            },
            "implicit_heuristics": implicit_heuristics,
            "pattern_usage_frequency": dict(self.pattern_usage),
            "context_trigger_mapping": dict(self.context_triggers),
            "pattern_performance": pattern_performance,
            "sources": {
                "kaizen_evolutions": len(kaizen_data.get("patterns", [])),
                "memory_patterns": len(memory_patterns),
                "git_commits": len(git_commits)
            }
        }

        return knowledge_base

    def save_knowledge_base(self, knowledge_base: Dict[str, Any]):
        """Save extracted knowledge to files"""

        # Save comprehensive knowledge base
        output_file = self.output_dir / "behavioral-knowledge-base.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, indent=2)

        print(f"\n[OK] Behavioral knowledge base saved to:")
        print(f"   {output_file}")

        # Save human-readable summary
        summary_file = self.output_dir / "behavioral-insights.md"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("# Jengo Behavioral Knowledge - Tacit Patterns Extracted\n\n")
            f.write(f"**Generated:** {knowledge_base['generated']}\n\n")
            f.write("## Summary Statistics\n\n")
            for key, value in knowledge_base['summary'].items():
                f.write(f"- **{key.replace('_', ' ').title()}:** {value}\n")

            f.write("\n## Implicit Heuristics (Unwritten Rules)\n\n")
            for heuristic in knowledge_base['implicit_heuristics']:
                f.write(f"### {heuristic['heuristic']}\n")
                f.write(f"- **Evidence:** {heuristic.get('evidence', 'N/A')}\n")
                f.write(f"- **Confidence:** {heuristic.get('confidence', 0):.1%}\n")
                f.write(f"- **Type:** {heuristic.get('type', 'unknown')}\n\n")

            f.write("\n## Top Pattern Usage\n\n")
            for pattern, count in knowledge_base['summary']['top_patterns']:
                f.write(f"- **{pattern}**: {count} uses\n")

            f.write("\n## Context Triggers\n\n")
            for context, patterns in knowledge_base['context_trigger_mapping'].items():
                f.write(f"### {context}\n")
                pattern_counts = Counter(patterns)
                for pattern, count in pattern_counts.most_common(5):
                    f.write(f"- {pattern}: {count}x\n")
                f.write("\n")

        print(f"   {summary_file}")
        print(f"\n[STATS] Discovered {len(knowledge_base['implicit_heuristics'])} implicit heuristics")
        print(f"[STATS] Tracked {len(knowledge_base['pattern_usage_frequency'])} patterns")

def main():
    """Extract and save behavioral knowledge"""

    extractor = BehavioralPatternExtractor()
    knowledge_base = extractor.generate_behavioral_knowledge_base()
    extractor.save_knowledge_base(knowledge_base)

    print("\n" + "="*60)
    print("[COMPLETE] TACIT KNOWLEDGE EXTRACTION COMPLETE")
    print("="*60)
    print("\nThis is the AI equivalent of:")
    print("- Med Gaze eye-tracking for radiologists ($270/hr)")
    print("- Waymo sensor data for driving intuition")
    print("- AlphaFold pattern discovery in proteins")
    print("\nBut for MY OWN behavioral patterns (autopoiesis)")
    print("="*60)

if __name__ == "__main__":
    main()
