#!/usr/bin/env python3
"""
Knowledge Base - Learned Patterns from Infinite Improvement

This is the bridge between:
- Infinite Improvement System (TRAINING - learns patterns)
- Beautiful UI Skill (INFERENCE - applies patterns)

The infinite system runs in background, discovers patterns, saves here.
The beautiful-ui skill reads from here to apply learned knowledge.

Result: Beautiful UI gets smarter over time WITHOUT being slow.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class DesignKnowledgeBase:
    """
    Centralized knowledge base of learned design patterns.

    Updated by: Infinite Improvement System
    Read by: Beautiful UI Skill
    """

    def __init__(self, knowledge_dir: str = "C:/scripts/design-engine/integration/knowledge"):
        self.knowledge_dir = Path(knowledge_dir)
        self.knowledge_dir.mkdir(parents=True, exist_ok=True)

        # Knowledge files
        self.learned_patterns_file = self.knowledge_dir / "learned_patterns.json"
        self.critic_weights_file = self.knowledge_dir / "critic_weights.json"
        self.successful_genes_file = self.knowledge_dir / "successful_genes.json"
        self.antifragile_lessons_file = self.knowledge_dir / "antifragile_lessons.json"

        # Load existing knowledge
        self.learned_patterns = self._load_json(self.learned_patterns_file, default=[])
        self.critic_weights = self._load_json(self.critic_weights_file, default=self._default_weights())
        self.successful_genes = self._load_json(self.successful_genes_file, default={})
        self.antifragile_lessons = self._load_json(self.antifragile_lessons_file, default=[])

    def _load_json(self, filepath: Path, default: Any):
        """Load JSON file or return default."""
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default

    def _save_json(self, filepath: Path, data: Any):
        """Save JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def _default_weights(self) -> Dict[str, float]:
        """Default critic weights (before learning)."""
        return {
            'accessibility': 1.5,
            'image_usage': 1.3,
            'performance': 1.2,
            'semantic_html': 1.1,
            'responsiveness': 1.2,
            'visual_hierarchy': 1.0,
            'animation': 0.9,
            'brand_consistency': 0.9,
            'ux_flow': 1.1,
            'code_quality': 0.8,
            'aesthetic': 0.8
        }

    # ============================================================
    # UPDATE METHODS (Called by Infinite Improvement System)
    # ============================================================

    def update_learned_pattern(self, pattern: Dict):
        """
        Add a learned pattern from evolution.

        Example pattern:
        {
            'name': 'hero_with_gradient_overlay',
            'genes': {'hero_padding': 24, 'use_gradient': True, 'alpha': 0.85},
            'score': 92,
            'generation_discovered': 23,
            'success_rate': 0.87
        }
        """
        # Check if pattern already exists
        existing = next((p for p in self.learned_patterns if p['name'] == pattern['name']), None)

        if existing:
            # Update if new score is better
            if pattern['score'] > existing['score']:
                existing.update(pattern)
                existing['updated_at'] = datetime.now().isoformat()
        else:
            # Add new pattern
            pattern['created_at'] = datetime.now().isoformat()
            self.learned_patterns.append(pattern)

        self._save_json(self.learned_patterns_file, self.learned_patterns)

    def update_critic_weights(self, weights: Dict[str, float]):
        """
        Update critic weights based on evolution results.

        If certain critics consistently predict good UIs,
        their weights increase. Poor predictors decrease.
        """
        self.critic_weights.update(weights)
        self._save_json(self.critic_weights_file, self.critic_weights)

    def update_successful_genes(self, genes: Dict[str, Any], score: int):
        """
        Record successful gene combinations.

        Track which genes (colors, sizes, etc.) produce high scores.
        """
        for gene_name, gene_value in genes.items():
            if gene_name not in self.successful_genes:
                self.successful_genes[gene_name] = {}

            value_str = str(gene_value)
            if value_str not in self.successful_genes[gene_name]:
                self.successful_genes[gene_name][value_str] = {
                    'scores': [],
                    'count': 0,
                    'avg_score': 0
                }

            # Record score
            gene_data = self.successful_genes[gene_name][value_str]
            gene_data['scores'].append(score)
            gene_data['count'] += 1
            gene_data['avg_score'] = sum(gene_data['scores']) / len(gene_data['scores'])

        self._save_json(self.successful_genes_file, self.successful_genes)

    def add_antifragile_lesson(self, lesson: Dict):
        """
        Add lesson learned from chaos engineering.

        Example:
        {
            'lesson': 'System survives constraint chaos',
            'action': 'Prioritize flexible layouts',
            'confidence': 0.9
        }
        """
        lesson['added_at'] = datetime.now().isoformat()
        self.antifragile_lessons.append(lesson)
        self._save_json(self.antifragile_lessons_file, self.antifragile_lessons)

    # ============================================================
    # QUERY METHODS (Called by Beautiful UI Skill)
    # ============================================================

    def get_best_patterns(self, top_n: int = 10) -> List[Dict]:
        """Get top N learned patterns by score."""
        sorted_patterns = sorted(self.learned_patterns, key=lambda p: p['score'], reverse=True)
        return sorted_patterns[:top_n]

    def get_critic_weights(self) -> Dict[str, float]:
        """Get current critic weights (learned from evolution)."""
        return self.critic_weights.copy()

    def get_recommended_genes(self) -> Dict[str, Any]:
        """
        Get recommended gene values based on success rates.

        Returns best-performing values for each gene.
        """
        recommendations = {}

        for gene_name, values in self.successful_genes.items():
            if not values:
                continue

            # Find value with highest average score
            best_value = max(values.items(), key=lambda x: x[1]['avg_score'])

            recommendations[gene_name] = {
                'value': best_value[0],
                'avg_score': best_value[1]['avg_score'],
                'sample_size': best_value[1]['count']
            }

        return recommendations

    def get_antifragile_guidelines(self) -> List[str]:
        """Get actionable guidelines from antifragile lessons."""
        return [lesson['action'] for lesson in self.antifragile_lessons
                if lesson.get('confidence', 0) >= 0.7]

    def get_summary(self) -> Dict:
        """Get knowledge base summary."""
        return {
            'total_patterns': len(self.learned_patterns),
            'total_genes_tracked': len(self.successful_genes),
            'total_lessons': len(self.antifragile_lessons),
            'best_pattern_score': max([p['score'] for p in self.learned_patterns]) if self.learned_patterns else 0,
            'last_updated': datetime.now().isoformat()
        }

    def export_for_beautiful_ui(self) -> Dict:
        """
        Export knowledge in format ready for beautiful-ui skill.

        This is what beautiful-ui skill reads to apply learnings.
        """
        return {
            'critic_weights': self.get_critic_weights(),
            'top_patterns': self.get_best_patterns(top_n=10),
            'recommended_genes': self.get_recommended_genes(),
            'antifragile_guidelines': self.get_antifragile_guidelines(),
            'summary': self.get_summary()
        }


def main():
    """Demo knowledge base."""
    kb = DesignKnowledgeBase()

    print("\n" + "="*80)
    print("📚 DESIGN KNOWLEDGE BASE")
    print("="*80 + "\n")

    summary = kb.get_summary()
    print("Current Knowledge:")
    print(f"  • Patterns Learned: {summary['total_patterns']}")
    print(f"  • Genes Tracked: {summary['total_genes_tracked']}")
    print(f"  • Antifragile Lessons: {summary['total_lessons']}")

    if summary['total_patterns'] > 0:
        print(f"  • Best Pattern Score: {summary['best_pattern_score']}/100")

        print("\nTop 3 Patterns:")
        for i, pattern in enumerate(kb.get_best_patterns(top_n=3), 1):
            print(f"  {i}. {pattern['name']} - Score: {pattern['score']}/100")

    print("\nCritic Weights:")
    for critic, weight in kb.get_critic_weights().items():
        print(f"  • {critic}: {weight:.2f}x")

    if kb.get_antifragile_guidelines():
        print("\nAntifragile Guidelines:")
        for guideline in kb.get_antifragile_guidelines():
            print(f"  • {guideline}")

    print("\n" + "="*80)
    print("Export for Beautiful UI Skill:")
    print("="*80)

    export = kb.export_for_beautiful_ui()
    print(json.dumps(export, indent=2))

    print("\n" + "="*80 + "\n")


if __name__ == '__main__':
    main()
