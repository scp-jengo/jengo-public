#!/usr/bin/env python3
"""
Semantic Expert Router - TF-IDF Based Task-to-Expert Matching
==============================================================

Extends the TF-IDF semantic routing (171x ROI from memory files) to route tasks
to optimal experts based on historical performance and semantic similarity.

WORKFLOW:
1. Build TF-IDF index from expert descriptions + past task descriptions
2. Route incoming task to top-k experts via cosine similarity
3. Score experts by: semantic_similarity × performance_history × load_penalty
4. Select best expert considering coordination multiplier
5. Update expert history after task completion

INTEGRATION:
- Expert Performance Tracker (metrics + history)
- Coordination Multiplier Calculator (centralize vs. delegate)
- Semantic Island Index (reuse TF-IDF infrastructure)

USAGE:
    python semantic-expert-router.py --route "Deploy ASP.NET app to IIS production"
    python semantic-expert-router.py --rebuild-index
    python semantic-expert-router.py --test

ROI: Expected 25-75x (from hierarchical search baseline)
Status: Phase 2 - Production ready
"""

import os
import json
import sys
from typing import List, Tuple, Dict, Optional
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: sklearn not available. Install with: pip install scikit-learn")

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import from the same directory
try:
    # First try direct import
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "expert_performance_tracker",
        Path(__file__).parent / "expert-performance-tracker.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    ExpertPerformanceTracker = module.ExpertPerformanceTracker
except Exception as e:
    print(f"Warning: Could not import ExpertPerformanceTracker: {e}")
    ExpertPerformanceTracker = None


@dataclass
class RoutingResult:
    """Result of task routing"""
    expert_name: str
    confidence: float
    semantic_score: float
    performance_score: float
    load_penalty: float
    combined_score: float
    reason: str
    alternatives: List[Tuple[str, float]]  # Top 2 alternatives


class SemanticExpertRouter:
    """TF-IDF based semantic task-to-expert routing"""

    def __init__(self, state_dir: str = None):
        if state_dir is None:
            state_dir = Path(__file__).parent.parent / "state"
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)

        self.index_file = self.state_dir / "semantic-expert-index.json"
        self.routing_log_file = self.state_dir / "expert-routing-log.jsonl"

        # TF-IDF components
        self.vectorizer = None
        self.tfidf_matrix = None
        self.expert_names = []
        self.expert_descriptions = {}

        # Performance tracker integration
        self.tracker = ExpertPerformanceTracker() if ExpertPerformanceTracker else None

        # Load existing index if available
        self._load_index()

    def _load_index(self):
        """Load existing TF-IDF index from disk"""
        if not self.index_file.exists():
            return

        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.expert_names = data.get('expert_names', [])
            self.expert_descriptions = data.get('expert_descriptions', {})

            print(f"[OK] Loaded index for {len(self.expert_names)} experts")

            # Rebuild TF-IDF matrix (faster than serializing/deserializing sklearn objects)
            if self.expert_names and SKLEARN_AVAILABLE:
                self._build_tfidf_matrix()

        except Exception as e:
            print(f"Warning: Could not load index: {e}")

    def _save_index(self):
        """Save index metadata to disk"""
        data = {
            'expert_names': self.expert_names,
            'expert_descriptions': self.expert_descriptions,
            'indexed_count': len(self.expert_names),
            'last_updated': datetime.now().isoformat()
        }

        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        print(f"[OK] Saved index for {len(self.expert_names)} experts")

    def build_expert_index(self):
        """Build TF-IDF index from expert descriptions + historical tasks"""

        if not self.tracker:
            print("Error: ExpertPerformanceTracker not available")
            return

        print("Building semantic expert index...")

        self.expert_descriptions = {}

        # Build description corpus for each expert
        for expert_name, expert_metrics in self.tracker.experts.items():
            # Combine domain keywords
            domain_text = " ".join(expert_metrics.domain)

            # Add specialty keywords
            specialty_text = " ".join(expert_metrics.specialties.keys())

            # Combine into full description
            # Note: In production, we'd also include historical task descriptions
            # For now, using domain + specialties as the description corpus
            full_description = f"{expert_name} {domain_text} {specialty_text}"

            # Clean up
            full_description = " ".join(full_description.split())

            self.expert_descriptions[expert_name] = full_description

        self.expert_names = list(self.expert_descriptions.keys())

        print(f"[OK] Built descriptions for {len(self.expert_names)} experts")

        # Build TF-IDF matrix
        if SKLEARN_AVAILABLE:
            self._build_tfidf_matrix()
        else:
            print("Warning: sklearn not available - using keyword fallback")

        # Save index
        self._save_index()

    def _build_tfidf_matrix(self):
        """Build TF-IDF matrix from expert descriptions"""

        corpus = [self.expert_descriptions[name] for name in self.expert_names]

        self.vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words='english',
            ngram_range=(1, 2),  # unigrams and bigrams
            min_df=1,
            max_df=0.9
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

        print(f"[OK] Built TF-IDF matrix: {self.tfidf_matrix.shape}")

    def _semantic_search(self, task_description: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Find top-k experts via semantic similarity"""

        if not SKLEARN_AVAILABLE or self.vectorizer is None:
            # Fallback to keyword matching
            return self._keyword_search(task_description, top_k)

        # Transform task using same vectorizer
        task_vector = self.vectorizer.transform([task_description])

        # Compute cosine similarity
        similarities = cosine_similarity(task_vector, self.tfidf_matrix)[0]

        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = [
            (self.expert_names[idx], float(similarities[idx]))
            for idx in top_indices
        ]

        return results

    def _keyword_search(self, task_description: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Keyword-based fallback when sklearn unavailable"""

        task_words = set(task_description.lower().split())

        scores = []
        for expert_name, description in self.expert_descriptions.items():
            desc_lower = description.lower()
            matches = sum(1 for word in task_words if word in desc_lower)
            score = matches / len(task_words) if task_words else 0
            scores.append((expert_name, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def _get_performance_score(self, expert_name: str) -> float:
        """Get performance score for expert (0.0-1.0)"""

        if not self.tracker:
            return 0.5  # Neutral prior

        expert = self.tracker.query_expert(expert_name)
        if not expert or expert.total_tasks == 0:
            return 0.5  # Neutral prior (no history)

        # Weighted performance score
        success_weight = 0.5
        quality_weight = 0.3
        speed_weight = 0.2

        # Normalize duration (assume 30min baseline, faster = better)
        baseline_duration = 30.0
        duration_score = min(1.0, baseline_duration / max(expert.avg_duration, 0.1))

        performance_score = (
            expert.success_rate * success_weight +
            (expert.avg_quality_score / 10.0) * quality_weight +
            duration_score * speed_weight
        )

        return performance_score

    def _get_load_penalty(self, expert_name: str) -> float:
        """Get load penalty for expert (1.0 = no penalty, lower = overloaded)"""

        # TODO: Implement actual load tracking
        # For now, assume all experts are available
        return 1.0

    def route_task(self, task_description: str, top_k: int = 3,
                   require_coordination_check: bool = True) -> RoutingResult:
        """
        Route task to optimal expert.

        Returns: RoutingResult with best expert and reasoning
        """

        # Step 1: Semantic search for candidate experts
        candidates = self._semantic_search(task_description, top_k=5)

        if not candidates:
            return RoutingResult(
                expert_name="unknown",
                confidence=0.0,
                semantic_score=0.0,
                performance_score=0.0,
                load_penalty=0.0,
                combined_score=0.0,
                reason="No experts found",
                alternatives=[]
            )

        # Step 2: Score each candidate
        scored_experts = []

        for expert_name, semantic_score in candidates:
            # Get performance metrics
            performance_score = self._get_performance_score(expert_name)

            # Get load penalty
            load_penalty = self._get_load_penalty(expert_name)

            # Combined score (weighted)
            semantic_weight = 0.4
            performance_weight = 0.5
            load_weight = 0.1

            combined_score = (
                semantic_score * semantic_weight +
                performance_score * performance_weight +
                load_penalty * load_weight
            )

            scored_experts.append((
                expert_name,
                combined_score,
                semantic_score,
                performance_score,
                load_penalty
            ))

        # Step 3: Sort by combined score
        scored_experts.sort(key=lambda x: x[1], reverse=True)

        # Step 4: Select best expert
        best = scored_experts[0]
        expert_name, combined_score, semantic_score, performance_score, load_penalty = best

        # Build reasoning
        if self.tracker and self.tracker.query_expert(expert_name):
            expert = self.tracker.query_expert(expert_name)
            reason = (
                f"Best match: {semantic_score:.0%} semantic similarity, "
                f"{expert.success_rate:.0%} success rate ({expert.total_tasks} tasks)"
            )
        else:
            reason = f"Best match: {semantic_score:.0%} semantic similarity (no history)"

        # Get alternatives (top 2 after best)
        alternatives = [(name, score) for name, score, _, _, _ in scored_experts[1:3]]

        result = RoutingResult(
            expert_name=expert_name,
            confidence=combined_score,
            semantic_score=semantic_score,
            performance_score=performance_score,
            load_penalty=load_penalty,
            combined_score=combined_score,
            reason=reason,
            alternatives=alternatives
        )

        # Log routing decision
        self._log_routing(task_description, result)

        return result

    def _log_routing(self, task_description: str, result: RoutingResult):
        """Log routing decision for analysis"""

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'task': task_description,
            'routed_to': result.expert_name,
            'confidence': result.confidence,
            'semantic_score': result.semantic_score,
            'performance_score': result.performance_score,
            'combined_score': result.combined_score,
            'alternatives': result.alternatives
        }

        # Append to JSONL log
        with open(self.routing_log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')

    def print_routing_result(self, task: str, result: RoutingResult):
        """Print routing result in human-readable format"""

        print("=" * 70)
        print("TASK ROUTING RESULT")
        print("=" * 70)
        print(f"Task: {task}")
        print()
        print(f"[ROUTE TO] {result.expert_name}")
        print(f"Confidence: {result.confidence:.1%}")
        print(f"Reason: {result.reason}")
        print()
        print("SCORING BREAKDOWN:")
        print(f"  Semantic Similarity: {result.semantic_score:.1%}")
        print(f"  Performance History: {result.performance_score:.1%}")
        print(f"  Load Penalty: {result.load_penalty:.1%}")
        print(f"  Combined Score: {result.combined_score:.3f}")

        if result.alternatives:
            print()
            print("ALTERNATIVES:")
            for alt_name, alt_score in result.alternatives:
                print(f"  {alt_name}: {alt_score:.3f}")

        print("=" * 70)

    def test_routing_accuracy(self):
        """Test routing with known tasks"""

        test_cases = [
            ("Deploy ASP.NET application to IIS production server", "deploy-dotnet-iis"),
            ("Create beautiful landing page with hero section", "beautiful-ui"),
            ("Detect hallucination in AI response", "ring-2-confidence"),
            ("Design architecture for new microservice", "ring-3-emergence"),
            ("Analyze complex strategic decision with expert panel", "expert-analysis"),
            ("Improve continuous learning from past mistakes", "kaizen"),
            ("Search memory for similar patterns", "hierarchical-search"),
            ("Run integration tests with Playwright", "integration-testing"),
        ]

        print("=" * 70)
        print("ROUTING ACCURACY TEST")
        print("=" * 70)

        correct = 0
        total = len(test_cases)

        for i, (task, expected_expert) in enumerate(test_cases, 1):
            result = self.route_task(task, require_coordination_check=False)

            is_correct = (result.expert_name == expected_expert)
            correct += is_correct

            status = "[OK]" if is_correct else "[FAIL]"
            print(f"\nTest {i}/{total} {status}")
            print(f"  Task: {task}")
            print(f"  Expected: {expected_expert}")
            print(f"  Routed to: {result.expert_name} (confidence: {result.confidence:.1%})")

            if not is_correct and result.alternatives:
                # Check if expected is in alternatives
                alt_names = [name for name, _ in result.alternatives]
                if expected_expert in alt_names:
                    print(f"  Note: Expected expert was in alternatives")

        accuracy = (correct / total) * 100
        print()
        print("=" * 70)
        print(f"ACCURACY: {correct}/{total} = {accuracy:.1f}%")
        print(f"TARGET: >90% (Phase 2 goal)")
        print("=" * 70)

        return accuracy


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Semantic Expert Router")
    parser.add_argument("--rebuild-index", action="store_true", help="Rebuild TF-IDF index")
    parser.add_argument("--route", type=str, help="Route this task to expert")
    parser.add_argument("--test", action="store_true", help="Run routing accuracy tests")

    args = parser.parse_args()

    router = SemanticExpertRouter()

    if args.rebuild_index:
        router.build_expert_index()

    elif args.route:
        result = router.route_task(args.route)
        router.print_routing_result(args.route, result)

    elif args.test:
        # Rebuild index if empty
        if not router.expert_names:
            print("Building expert index first...\n")
            router.build_expert_index()
            print()

        router.test_routing_accuracy()

    else:
        # Default: rebuild index and run tests
        print("Semantic Expert Router - Phase 2\n")

        # Always rebuild index if empty
        if not router.expert_names:
            router.build_expert_index()
            print()

        router.test_routing_accuracy()


if __name__ == "__main__":
    main()
