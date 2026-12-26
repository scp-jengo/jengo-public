#!/usr/bin/env python3
"""
Analogy Engine - Solve Novel Problems via Structural Similarity

Maps unknown problems to known solutions by finding structural patterns.
Enables solving problems outside training distribution through analogical reasoning.
"""

import yaml
import re
from pathlib import Path
from collections import defaultdict

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from datetime import datetime

STATE_DIR = resolve_path("agentidentity/state")
PATTERN_INDEX = STATE_DIR / "pattern-domain-index.yaml"
ANALOGY_LOG = STATE_DIR / "analogy-solutions.yaml"

def decompose_problem(problem_text):
    """
    Decompose problem into structural elements.
    Returns: {
        'verbs': [...],
        'nouns': [...],
        'structure': 'pattern_type'
    }
    """
    text_lower = problem_text.lower()

    # Common problem structures
    structures = {
        'validation': ['validate', 'verify', 'check', 'ensure', 'confirm'],
        'transformation': ['convert', 'transform', 'migrate', 'refactor', 'change'],
        'deployment': ['deploy', 'install', 'setup', 'configure', 'provision'],
        'detection': ['detect', 'find', 'identify', 'discover', 'locate'],
        'optimization': ['optimize', 'improve', 'enhance', 'accelerate', 'reduce'],
        'integration': ['integrate', 'connect', 'link', 'combine', 'merge'],
        'automation': ['automate', 'schedule', 'trigger', 'orchestrate', 'coordinate'],
        'prevention': ['prevent', 'avoid', 'block', 'stop', 'protect'],
    }

    detected_structures = []
    for struct_type, keywords in structures.items():
        if any(kw in text_lower for kw in keywords):
            detected_structures.append(struct_type)

    # Extract verbs (action words)
    verb_pattern = r'\b(validate|verify|check|deploy|install|convert|transform|' \
                   r'detect|find|optimize|improve|integrate|connect|automate|' \
                   r'prevent|avoid|create|build|implement|fix|resolve)\w*\b'
    verbs = re.findall(verb_pattern, text_lower)

    # Extract nouns (technical entities)
    noun_pattern = r'\b(file|database|api|server|service|test|code|configuration|' \
                   r'branch|commit|deployment|migration|integration|pattern|error|' \
                   r'task|project|system|application|framework|library)\w*\b'
    nouns = re.findall(noun_pattern, text_lower)

    return {
        'verbs': list(set(verbs)),
        'nouns': list(set(nouns)),
        'structures': detected_structures,
        'original': problem_text
    }

def calculate_structural_similarity(problem_struct, pattern_struct):
    """
    Calculate structural similarity between problem and pattern.
    Returns score 0-100.
    """
    score = 0

    # Structure type match (highest weight)
    problem_types = set(problem_struct.get('structures', []))

    # Extract pattern structures from context
    pattern_text = pattern_struct.get('context', '').lower()
    pattern_types = []
    structures = {
        'validation': ['validate', 'verify', 'check', 'ensure'],
        'transformation': ['convert', 'transform', 'migrate', 'refactor'],
        'deployment': ['deploy', 'install', 'setup', 'configure'],
        'detection': ['detect', 'find', 'identify', 'discover'],
        'optimization': ['optimize', 'improve', 'enhance', 'accelerate'],
        'integration': ['integrate', 'connect', 'link', 'combine'],
        'automation': ['automate', 'schedule', 'trigger', 'orchestrate'],
        'prevention': ['prevent', 'avoid', 'block', 'stop'],
    }

    for struct_type, keywords in structures.items():
        if any(kw in pattern_text for kw in keywords):
            pattern_types.append(struct_type)

    pattern_types_set = set(pattern_types)

    # Structure overlap (40 points max)
    if problem_types and pattern_types_set:
        overlap = len(problem_types & pattern_types_set)
        total = len(problem_types | pattern_types_set)
        score += (overlap / total) * 40 if total > 0 else 0

    # Verb overlap (30 points max)
    problem_verbs = set(problem_struct.get('verbs', []))
    pattern_verbs = set(re.findall(r'\b(validate|verify|check|deploy|install|'
                                    r'convert|transform|detect|find|optimize|'
                                    r'improve|integrate|connect|automate|'
                                    r'prevent|avoid|create|build|implement|'
                                    r'fix|resolve)\w*\b',
                                    pattern_text))

    if problem_verbs and pattern_verbs:
        v_overlap = len(problem_verbs & pattern_verbs)
        v_total = len(problem_verbs | pattern_verbs)
        score += (v_overlap / v_total) * 30 if v_total > 0 else 0

    # Noun overlap (20 points max)
    problem_nouns = set(problem_struct.get('nouns', []))
    pattern_nouns = set(re.findall(r'\b(file|database|api|server|service|test|'
                                    r'code|configuration|branch|commit|deployment|'
                                    r'migration|integration|pattern|error|task|'
                                    r'project|system|application|framework|library)\w*\b',
                                    pattern_text))

    if problem_nouns and pattern_nouns:
        n_overlap = len(problem_nouns & pattern_nouns)
        n_total = len(problem_nouns | pattern_nouns)
        score += (n_overlap / n_total) * 20 if n_total > 0 else 0

    # Domain relevance (10 points max)
    domain = pattern_struct.get('domain', '')
    if any(d in domain for d in ['software', 'development', 'system', 'architecture']):
        score += 10

    return round(score, 1)

def find_analogous_patterns(problem_text, top_n=5):
    """
    Find patterns with highest structural similarity to the problem.
    Returns list of (pattern, similarity_score, mapping).
    """
    # Load patterns
    with open(PATTERN_INDEX, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    patterns = data.get('patterns', [])

    # Decompose problem
    problem_struct = decompose_problem(problem_text)

    # Calculate similarity for each pattern
    similarities = []
    for pattern in patterns:
        similarity = calculate_structural_similarity(problem_struct, pattern)
        if similarity > 20:  # Threshold for relevance
            similarities.append({
                'pattern': pattern,
                'similarity': similarity,
                'problem_structure': problem_struct,
            })

    # Sort by similarity
    similarities.sort(key=lambda x: x['similarity'], reverse=True)

    return similarities[:top_n]

def generate_analogous_solution(problem_text, analogies):
    """
    Generate solution by mapping from analogous patterns.
    """
    if not analogies:
        return {
            'solution': 'No analogous patterns found. This problem may require novel approaches.',
            'confidence': 0.0,
            'reasoning': 'Insufficient structural similarity to existing knowledge.'
        }

    top_analogy = analogies[0]
    pattern = top_analogy['pattern']
    similarity = top_analogy['similarity']

    # Extract solution structure from pattern
    pattern_context = pattern.get('context', '')
    pattern_title = pattern.get('title', '')

    # Generate mapped solution
    solution_parts = []

    # Identify the core action from the pattern
    if 'Action:' in pattern_context:
        action_text = pattern_context.split('Action:')[1].split('\n')[0].strip()
        solution_parts.append(f"Primary approach: {action_text}")

    # Map the structure
    problem_struct = top_analogy['problem_structure']
    solution_parts.append(f"\nStructural mapping from '{pattern_title}':")
    solution_parts.append(f"- Problem structure: {', '.join(problem_struct['structures'])}")
    solution_parts.append(f"- Key actions: {', '.join(problem_struct['verbs'])}")
    solution_parts.append(f"- Target entities: {', '.join(problem_struct['nouns'])}")

    # Add supporting analogies
    if len(analogies) > 1:
        solution_parts.append(f"\nSupporting patterns:")
        for i, analogy in enumerate(analogies[1:3], 1):
            p = analogy['pattern']
            solution_parts.append(f"  {i}. {p.get('title', 'Unknown')} (similarity: {analogy['similarity']:.1f}%)")

    solution = '\n'.join(solution_parts)
    confidence = min(similarity / 100.0, 0.95)  # Cap at 95%

    reasoning = f"Found {len(analogies)} structurally similar patterns. " \
                f"Top match: '{pattern_title}' with {similarity:.1f}% structural similarity."

    return {
        'solution': solution,
        'confidence': confidence,
        'reasoning': reasoning,
        'analogies': analogies
    }

def solve_by_analogy(problem_text):
    """
    Main entry point: solve a novel problem using analogical reasoning.
    """
    print(f"ANALOGY ENGINE - Structural Problem Solving")
    print("=" * 70)
    print(f"\nPROBLEM: {problem_text}")
    print()

    # Find analogous patterns
    print("Finding analogous patterns...")
    analogies = find_analogous_patterns(problem_text, top_n=5)

    if not analogies:
        print("[!] No analogous patterns found (similarity < 20%)")
        return None

    print(f"[OK] Found {len(analogies)} analogous patterns\n")

    # Display analogies
    print("ANALOGOUS PATTERNS:")
    for i, analogy in enumerate(analogies, 1):
        pattern = analogy['pattern']
        similarity = analogy['similarity']

        # Sanitize Unicode for Windows console
        title = pattern.get('title', 'Unknown').encode('ascii', 'ignore').decode('ascii')
        domain = pattern.get('domain', 'unknown').encode('ascii', 'ignore').decode('ascii')
        source = pattern.get('source_file', 'unknown').encode('ascii', 'ignore').decode('ascii')

        print(f"\n  {i}. {title} (similarity: {similarity:.1f}%)")
        print(f"     Domain: {domain}")
        print(f"     Source: {source}")

        # Show first 100 chars of context
        context = pattern.get('context', '')[:100].encode('ascii', 'ignore').decode('ascii')
        if len(pattern.get('context', '')) > 100:
            context += '...'
        print(f"     Context: {context}")

    # Generate solution
    print("\n" + "=" * 70)
    print("ANALOGOUS SOLUTION:")
    solution_data = generate_analogous_solution(problem_text, analogies)

    # Sanitize Unicode for Windows console
    solution_text = solution_data['solution'].encode('ascii', 'ignore').decode('ascii')
    reasoning_text = solution_data['reasoning'].encode('ascii', 'ignore').decode('ascii')

    print(f"\n{solution_text}")
    print(f"\nConfidence: {solution_data['confidence']:.1%}")
    print(f"Reasoning: {reasoning_text}")

    # Log the analogy
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'problem': problem_text,
        'solution': solution_data['solution'],
        'confidence': solution_data['confidence'],
        'analogies_used': [
            {
                'title': a['pattern'].get('title'),
                'similarity': a['similarity'],
                'domain': a['pattern'].get('domain')
            }
            for a in analogies[:3]
        ]
    }

    # Save to log
    if ANALOGY_LOG.exists():
        with open(ANALOGY_LOG, 'r', encoding='utf-8') as f:
            logs = yaml.safe_load(f) or {'solutions': []}
    else:
        logs = {'solutions': []}

    logs['solutions'].append(log_entry)
    logs['total_solutions'] = len(logs['solutions'])
    logs['last_updated'] = datetime.now().isoformat()

    with open(ANALOGY_LOG, 'w', encoding='utf-8') as f:
        yaml.dump(logs, f, default_flow_style=False)

    print(f"\n[VALIDATION] Analogy logged - novel problem solving enabled")

    return solution_data

# Example usage
if __name__ == '__main__':
    # Test with a novel problem
    test_problems = [
        "How do I validate that a ClickUp task is actually complete before moving it to testing?",
        "I need to deploy a React application to a Windows IIS server with proper routing",
        "How can I detect when two parallel agents are working on the same branch?",
    ]

    for problem in test_problems:
        solve_by_analogy(problem)
        print("\n" + "=" * 70 + "\n")
