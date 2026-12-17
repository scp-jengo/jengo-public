#!/usr/bin/env python3
"""
Mathematical Complexity Analysis Framework

Uses D/K/P/n model for quantifying system complexity:
- D (Dependencies): Coupling depth and breadth
- K (Knowledge): Information density required
- P (Paths): Execution flow complexity
- n (Scale): Linear growth factor

Formula: Complexity = D * K * P * n

Status: reference implementation
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict


@dataclass
class ComplexityMetrics:
    """Complexity analysis results"""
    dependencies: float  # D: Coupling complexity
    knowledge: float     # K: Information density
    paths: float         # P: Execution paths
    scale: float         # n: Linear scale factor
    total: float         # D * K * P * n
    risk_level: str      # LOW / MEDIUM / HIGH / CRITICAL


class ComplexityAnalyzer:
    """Analyzes codebase complexity using D/K/P/n mathematical framework"""

    def __init__(self, root_path: str):
        self.root_path = Path(root_path)

    def analyze_file(self, file_path: str) -> ComplexityMetrics:
        """Analyze single file complexity"""
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = path.read_text(encoding='utf-8', errors='ignore')

        # Calculate D (Dependencies)
        dependencies = self._calculate_dependencies(content, path.suffix)

        # Calculate K (Knowledge)
        knowledge = self._calculate_knowledge(content)

        # Calculate P (Paths)
        paths = self._calculate_paths(content, path.suffix)

        # Calculate n (Scale)
        scale = self._calculate_scale(content)

        # Total complexity
        total = dependencies * knowledge * paths * scale

        # Risk assessment
        risk_level = self._assess_risk(total)

        return ComplexityMetrics(
            dependencies=dependencies,
            knowledge=knowledge,
            paths=paths,
            scale=scale,
            total=total,
            risk_level=risk_level
        )

    def analyze_directory(self, extensions: List[str] = None) -> Dict[str, ComplexityMetrics]:
        """Analyze all files in directory"""
        if extensions is None:
            extensions = ['.py', '.cs', '.ts', '.tsx', '.js', '.jsx']

        results = {}

        for ext in extensions:
            for file_path in self.root_path.rglob(f'*{ext}'):
                try:
                    metrics = self.analyze_file(str(file_path))
                    relative_path = file_path.relative_to(self.root_path)
                    results[str(relative_path)] = metrics
                except Exception as e:
                    print(f"Error analyzing {file_path}: {e}")

        return results

    def _calculate_dependencies(self, content: str, extension: str) -> float:
        """Calculate D: Dependency complexity"""
        patterns = {
            '.py': r'(?:from|import)\s+[\w.]+',
            '.cs': r'using\s+[\w.]+;',
            '.ts': r'import\s+.*?from\s+[\'"].*?[\'"]',
            '.tsx': r'import\s+.*?from\s+[\'"].*?[\'"]',
            '.js': r'(?:import|require)\s*\(',
            '.jsx': r'import\s+.*?from\s+[\'"].*?[\'"]'
        }

        pattern = patterns.get(extension, r'import|using|from|require')
        imports = len(re.findall(pattern, content))

        # Normalize: 1-10 imports = 1.0, 50+ = 5.0
        return min(5.0, 1.0 + (imports / 10))

    def _calculate_knowledge(self, content: str) -> float:
        """Calculate K: Knowledge density (concepts per line)"""
        lines = [l.strip() for l in content.split('\n') if l.strip() and not l.strip().startswith(('#', '//'))]

        if not lines:
            return 1.0

        # Count concepts: classes, functions, variables, operators
        concepts = 0
        concepts += len(re.findall(r'\bclass\s+\w+', content))
        concepts += len(re.findall(r'\bdef\s+\w+|function\s+\w+|async\s+\w+', content))
        concepts += len(re.findall(r'\b(?:if|for|while|switch|try|catch)\b', content))
        concepts += len(re.findall(r'[=<>!+\-*/%&|^]', content))

        density = concepts / len(lines)

        # Normalize: 0.5-2.0 concepts/line = 1.0-3.0
        return min(3.0, max(1.0, density * 2))

    def _calculate_paths(self, content: str, extension: str) -> float:
        """Calculate P: Execution path complexity (cyclomatic)"""
        # Count decision points
        decisions = 0
        decisions += len(re.findall(r'\bif\b', content))
        decisions += len(re.findall(r'\belse\b', content))
        decisions += len(re.findall(r'\bfor\b', content))
        decisions += len(re.findall(r'\bwhile\b', content))
        decisions += len(re.findall(r'\bswitch\b', content))
        decisions += len(re.findall(r'\bcase\b', content))
        decisions += len(re.findall(r'\btry\b', content))
        decisions += len(re.findall(r'\bcatch\b', content))
        decisions += len(re.findall(r'\b(?:&&|\|\|)\b', content))
        decisions += len(re.findall(r'\?', content))  # Ternary

        # Cyclomatic complexity approximation: M = E - N + 2P
        # Simplified: decisions + 1
        cyclomatic = decisions + 1

        # Normalize: 1-10 paths = 1.0-2.0, 50+ = 5.0
        return min(5.0, 1.0 + (cyclomatic / 10))

    def _calculate_scale(self, content: str) -> float:
        """Calculate n: Linear scale factor (lines of code)"""
        lines = [l for l in content.split('\n') if l.strip() and not l.strip().startswith(('#', '//'))]
        loc = len(lines)

        # Normalize: 100 lines = 1.0, 1000 lines = 2.0, 5000+ = 5.0
        return min(5.0, max(1.0, loc / 100))

    def _assess_risk(self, complexity: float) -> str:
        """Assess risk level based on total complexity"""
        if complexity < 10:
            return "LOW"
        elif complexity < 50:
            return "MEDIUM"
        elif complexity < 200:
            return "HIGH"
        else:
            return "CRITICAL"

    def generate_report(self, results: Dict[str, ComplexityMetrics]) -> str:
        """Generate human-readable complexity report"""
        report = []
        report.append("# Complexity Analysis Report\n")

        # Summary statistics
        if results:
            total_files = len(results)
            avg_complexity = sum(m.total for m in results.values()) / total_files

            risk_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
            for metrics in results.values():
                risk_counts[metrics.risk_level] += 1

            report.append(f"## Summary\n")
            report.append(f"- Total files analyzed: {total_files}")
            report.append(f"- Average complexity: {avg_complexity:.2f}")
            report.append(f"- Risk distribution:")
            for level, count in risk_counts.items():
                pct = (count / total_files) * 100
                report.append(f"  - {level}: {count} ({pct:.1f}%)")
            report.append("")

            # Top 10 most complex files
            sorted_files = sorted(results.items(), key=lambda x: x[1].total, reverse=True)[:10]

            report.append(f"## Top 10 Most Complex Files\n")
            for file_path, metrics in sorted_files:
                report.append(f"### {file_path}")
                report.append(f"- Total complexity: {metrics.total:.2f} ({metrics.risk_level})")
                report.append(f"- Dependencies (D): {metrics.dependencies:.2f}")
                report.append(f"- Knowledge (K): {metrics.knowledge:.2f}")
                report.append(f"- Paths (P): {metrics.paths:.2f}")
                report.append(f"- Scale (n): {metrics.scale:.2f}")
                report.append("")

        return '\n'.join(report)


def main():
    """CLI interface"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: complexity-analyzer.py <path> [--json]")
        print("  Analyzes code complexity using D/K/P/n mathematical framework")
        sys.exit(1)

    target_path = sys.argv[1]
    output_json = '--json' in sys.argv

    analyzer = ComplexityAnalyzer(target_path)

    if os.path.isfile(target_path):
        # Analyze single file
        metrics = analyzer.analyze_file(target_path)

        if output_json:
            print(json.dumps(asdict(metrics), indent=2))
        else:
            print(f"Complexity Analysis: {target_path}")
            print(f"  Dependencies (D): {metrics.dependencies:.2f}")
            print(f"  Knowledge (K): {metrics.knowledge:.2f}")
            print(f"  Paths (P): {metrics.paths:.2f}")
            print(f"  Scale (n): {metrics.scale:.2f}")
            print(f"  Total: {metrics.total:.2f} ({metrics.risk_level})")
    else:
        # Analyze directory
        results = analyzer.analyze_directory()

        if output_json:
            output = {k: asdict(v) for k, v in results.items()}
            print(json.dumps(output, indent=2))
        else:
            print(analyzer.generate_report(results))


if __name__ == '__main__':
    main()
