"""Core entropy calculation for degrees of freedom measurement."""

import numpy as np
from typing import List, Dict, Optional
from dataclasses import dataclass
from collections import Counter


@dataclass
class EntropyResult:
    """Result of entropy calculation."""

    entropy: float  # H(A|s) in bits
    num_actions: int  # |A| - size of action set
    action_distribution: Dict[str, float]  # P(a|s) per action
    uncertainty: float  # Normalized entropy (0-1)

    def __repr__(self) -> str:
        return (
            f"EntropyResult(entropy={self.entropy:.3f} bits, "
            f"num_actions={self.num_actions}, "
            f"uncertainty={self.uncertainty:.3f})"
        )


def calculate_entropy(
    action_labels: List[str],
    base: float = 2.0,
    normalize: bool = False
) -> EntropyResult:
    """
    Calculate Shannon entropy H(A|s) from action distribution.

    Formula: H(A|s) = -∑ P(a|s) log₂ P(a|s)

    Args:
        action_labels: List of action class labels (equivalence classes)
        base: Logarithm base (2 for bits, e for nats)
        normalize: If True, return entropy / log(|A|) ∈ [0,1]

    Returns:
        EntropyResult with entropy score and distribution

    Examples:
        >>> actions = ["cooperate", "cooperate", "defect", "negotiate"]
        >>> result = calculate_entropy(actions)
        >>> print(f"DF: {result.entropy:.2f} bits")
        DF: 1.50 bits
    """
    if not action_labels:
        return EntropyResult(
            entropy=0.0,
            num_actions=0,
            action_distribution={},
            uncertainty=0.0
        )

    # Count action frequencies
    counts = Counter(action_labels)
    total = len(action_labels)
    num_actions = len(counts)

    # Compute P(a|s) for each action
    action_dist = {action: count / total for action, count in counts.items()}

    # Calculate Shannon entropy: H = -∑ p log p
    entropy = 0.0
    for prob in action_dist.values():
        if prob > 0:  # Handle log(0) = undefined
            entropy -= prob * np.log(prob) / np.log(base)

    # Normalized entropy (uncertainty ∈ [0,1])
    max_entropy = np.log(num_actions) / np.log(base) if num_actions > 1 else 1.0
    uncertainty = entropy / max_entropy if max_entropy > 0 else 0.0

    if normalize:
        entropy = uncertainty

    return EntropyResult(
        entropy=entropy,
        num_actions=num_actions,
        action_distribution=action_dist,
        uncertainty=uncertainty
    )


def calculate_conditional_entropy(
    action_labels: List[str],
    context_labels: List[str],
    base: float = 2.0
) -> float:
    """
    Calculate conditional entropy H(A|C) where C = context.

    H(A|C) = ∑ P(c) H(A|C=c)

    Useful for measuring how much DF remains after accounting for context.

    Args:
        action_labels: Action taken for each sample
        context_labels: Context label for each sample
        base: Logarithm base

    Returns:
        Conditional entropy in bits (or nats if base=e)
    """
    if len(action_labels) != len(context_labels):
        raise ValueError("action_labels and context_labels must have same length")

    # Group by context
    context_groups: Dict[str, List[str]] = {}
    for action, context in zip(action_labels, context_labels):
        if context not in context_groups:
            context_groups[context] = []
        context_groups[context].append(action)

    # Calculate H(A|C) = ∑ P(c) H(A|c)
    total = len(action_labels)
    conditional_entropy = 0.0

    for context, actions in context_groups.items():
        p_context = len(actions) / total
        h_actions_given_context = calculate_entropy(actions, base=base).entropy
        conditional_entropy += p_context * h_actions_given_context

    return conditional_entropy


def calculate_mutual_information(
    action_labels: List[str],
    context_labels: List[str],
    base: float = 2.0
) -> float:
    """
    Calculate mutual information I(A; C) = H(A) - H(A|C).

    Measures how much knowing context C reduces uncertainty about action A.

    High I(A;C) = context strongly determines action (low DF after context)
    Low I(A;C) = action independent of context (high DF)

    Args:
        action_labels: Action taken for each sample
        context_labels: Context label for each sample
        base: Logarithm base

    Returns:
        Mutual information in bits
    """
    h_a = calculate_entropy(action_labels, base=base).entropy
    h_a_given_c = calculate_conditional_entropy(action_labels, context_labels, base=base)
    return h_a - h_a_given_c


def calculate_df_fidelity_ratio(
    signal_entropy: float,
    output_entropy: float
) -> float:
    """
    Calculate DF fidelity ratio = H_output / H_signal.

    Interpretation:
    - ≈1.0 (0.85-1.15): DF preserved (formation success)
    - <0.7: DF compressed (over-constraint, poor generalization)
    - >1.3: DF expanded (hallucination, instability)

    Args:
        signal_entropy: H(A|s) from formation examples (baseline)
        output_entropy: H(A|s) from generated responses

    Returns:
        Fidelity ratio (dimensionless)
    """
    if signal_entropy == 0:
        return 0.0 if output_entropy == 0 else float('inf')
    return output_entropy / signal_entropy


# Convenience functions for common use cases

def df_score_from_responses(responses: List[str], **kwargs) -> EntropyResult:
    """
    Quick DF score calculation from raw response strings.
    Treats each unique response as a separate action.

    Args:
        responses: List of response strings
        **kwargs: Passed to calculate_entropy

    Returns:
        EntropyResult
    """
    return calculate_entropy(responses, **kwargs)


def df_score_from_clusters(cluster_assignments: List[int], **kwargs) -> EntropyResult:
    """
    Calculate DF from cluster assignments (e.g., from semantic clustering).

    Args:
        cluster_assignments: Cluster ID for each response (0, 1, 2, ...)
        **kwargs: Passed to calculate_entropy

    Returns:
        EntropyResult
    """
    cluster_labels = [f"cluster_{i}" for i in cluster_assignments]
    return calculate_entropy(cluster_labels, **kwargs)
