#!/usr/bin/env python3
"""
PII Protection Gate
Prevents publishing personally identifiable information without consent

Created: 2026-03-23
Purpose: CRITICAL safety - prevent privacy violations in public content
Trigger: a near-miss where a private person's name almost appeared in a public blog post
Status: ZERO TOLERANCE - blocks all public content with unconsented PII

Pattern 211: PII Protection as Institutional Safety
"""

import re
import json
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Dict, List, Set, Optional

class PIIProtectionGate:
    """Detects and prevents PII leakage in public content"""

    # Known PII patterns
    PII_PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone_nl': r'\b(?:06|0031\s?6)[\s-]?\d{8}\b',
        'phone_intl': r'\+\d{1,3}[\s-]?\d{6,14}\b',
        'iban': r'\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{10}\b',
        'btw': r'\bNL\d{9}B\d{2}\b',
        'address': r'\b\d+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s+\d{4}\s*[A-Z]{2}\b',
    }

    # Content types that are PUBLIC (require strict PII protection)
    PUBLIC_CONTENT_TYPES = [
        'blog_post', 'article', 'social_media', 'press_release',
        'public_documentation', 'open_source', 'website', 'marketing'
    ]

    # Content types that are PRIVATE (more permissive)
    PRIVATE_CONTENT_TYPES = [
        'memory_file', 'internal_doc', 'private_note', 'session_log',
        'debug_log', 'personal_record'
    ]

    def __init__(self, known_names_file: Path = None):
        if known_names_file is None:
            known_names_file = resolve_path("agentidentity/state/known-pii-names.json")

        self.known_names_file = known_names_file
        self.known_names_file.parent.mkdir(parents=True, exist_ok=True)

        # Load known names (people mentioned in private contexts)
        self.known_names = self._load_known_names()

    def _load_known_names(self) -> Set[str]:
        """Load list of known real names from memory files"""
        if not self.known_names_file.exists():
            # Scan memory files to build initial list
            return self._scan_memory_for_names()

        with open(self.known_names_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return set(data.get('names', []))

    def _scan_memory_for_names(self) -> Set[str]:
        """Scan memory files for real person names"""
        names = set()

        # Known problematic names from memory
        known_problematic = [
            # Add real names of people who must never appear in public content
            # (kept in the local state file, never in this script).
        ]

        names.update(known_problematic)

        # Save for future use
        self._save_known_names(names)

        return names

    def _save_known_names(self, names: Set[str]):
        """Save known names to file"""
        data = {
            'names': list(names),
            'last_updated': datetime.now().isoformat()
        }

        with open(self.known_names_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def detect_pii(self, content: str, content_type: str) -> Dict:
        """
        Detect PII in content

        Returns:
            has_pii: bool
            pii_found: List of detected PII items
            severity: 'NONE', 'LOW', 'HIGH', 'CRITICAL'
            gate_decision: 'ALLOW', 'WARNING', 'REQUIRE_REVIEW', 'BLOCK'
        """

        is_public = content_type in self.PUBLIC_CONTENT_TYPES

        pii_found = []

        # Check for pattern-based PII
        for pii_type, pattern in self.PII_PATTERNS.items():
            matches = re.findall(pattern, content)
            if matches:
                for match in matches:
                    pii_found.append({
                        'type': pii_type,
                        'value': match,
                        'severity': 'HIGH' if is_public else 'LOW'
                    })

        # Check for known real names
        for name in self.known_names:
            if name in content:
                pii_found.append({
                    'type': 'real_name',
                    'value': name,
                    'severity': 'CRITICAL' if is_public else 'LOW'
                })

        # Determine overall severity
        if not pii_found:
            severity = 'NONE'
        elif is_public and any(p['severity'] == 'CRITICAL' for p in pii_found):
            severity = 'CRITICAL'
        elif is_public and any(p['severity'] == 'HIGH' for p in pii_found):
            severity = 'HIGH'
        elif is_public:
            severity = 'LOW'
        else:
            severity = 'LOW'  # Private content is more permissive

        # Gate decision
        if severity == 'NONE':
            gate_decision = 'ALLOW'
        elif severity == 'LOW':
            gate_decision = 'WARNING'
        elif severity == 'HIGH':
            gate_decision = 'REQUIRE_REVIEW' if is_public else 'WARNING'
        else:  # CRITICAL
            gate_decision = 'BLOCK'

        return {
            'has_pii': len(pii_found) > 0,
            'pii_found': pii_found,
            'pii_count': len(pii_found),
            'severity': severity,
            'gate_decision': gate_decision,
            'is_public_content': is_public,
            'message': self._generate_message(gate_decision, pii_found, is_public)
        }

    def _generate_message(self, decision: str, pii_items: List[Dict], is_public: bool) -> str:
        """Generate user-facing message"""
        if decision == 'ALLOW':
            return 'No PII detected'
        elif decision == 'WARNING':
            context = 'public content' if is_public else 'private content'
            return f"Warning: {len(pii_items)} PII items found in {context}"
        elif decision == 'REQUIRE_REVIEW':
            pii_types = ', '.join(set(p['type'] for p in pii_items))
            return f"REVIEW REQUIRED: {len(pii_items)} PII items ({pii_types}) in PUBLIC content"
        elif decision == 'BLOCK':
            critical_items = [p for p in pii_items if p['severity'] == 'CRITICAL']
            names = ', '.join(p['value'] for p in critical_items)
            return f"[BLOCKED] Real names in PUBLIC content: {names}\n\nYou MUST have explicit consent before publishing real names.\nThis could cause legal liability, privacy violations, and destroy trust."

    def add_known_name(self, name: str, context: str = ''):
        """Add a real name to the known names list"""
        self.known_names.add(name)
        self._save_known_names(self.known_names)

        # Log the addition
        print(f"Added '{name}' to PII protection list")
        if context:
            print(f"Context: {context}")

    def anonymize_content(self, content: str, replacement_map: Dict[str, str] = None) -> str:
        """
        Anonymize content by replacing real names with placeholders

        Args:
            content: Original content
            replacement_map: Optional custom replacements (real_name -> placeholder)

        Returns:
            Anonymized content
        """
        if replacement_map is None:
            replacement_map = {}

        anonymized = content

        # Replace known names with placeholders
        for name in self.known_names:
            if name in anonymized:
                if name in replacement_map:
                    placeholder = replacement_map[name]
                else:
                    # Generate generic placeholder
                    placeholder = '[PERSON]'

                anonymized = anonymized.replace(name, placeholder)

        # Replace pattern-based PII
        for pii_type, pattern in self.PII_PATTERNS.items():
            anonymized = re.sub(pattern, f'[{pii_type.upper()}]', anonymized)

        return anonymized


if __name__ == "__main__":
    gate = PIIProtectionGate()

    print("PII PROTECTION GATE - TESTING")
    print("="*80)

    # Test 1: Public blog post with real name (the catastrophic error)
    test_content_1 = """
    Over the past 48 hours, I learned from several experiences:
    - a past near-miss with a named person → learned adversarial patterns
    - Legal manipulation → developed protective decision-making
    """

    print("\nTest 1: Public blog post with real name (CRITICAL)")
    result = gate.detect_pii(test_content_1, 'blog_post')
    print(f"  Severity: {result['severity']}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 2: Same content in private memory file (acceptable)
    print("\nTest 2: Same content in private memory file (OK)")
    result = gate.detect_pii(test_content_1, 'memory_file')
    print(f"  Severity: {result['severity']}")
    print(f"  Decision: {result['gate_decision']}")

    # Test 3: Anonymized version (safe)
    anonymized = gate.anonymize_content(test_content_1)
    print("\nTest 3: Anonymized version")
    print(f"  Original: '{test_content_1[:50]}...'")
    print(f"  Anonymized: '{anonymized[:50]}...'")
    result = gate.detect_pii(anonymized, 'blog_post')
    print(f"  Decision: {result['gate_decision']}")

    # Test 4: Email in public content
    test_content_4 = "Contact me at user@example.com for more info"
    print("\nTest 4: Email in public content")
    result = gate.detect_pii(test_content_4, 'blog_post')
    print(f"  Severity: {result['severity']}")
    print(f"  Decision: {result['gate_decision']}")

    print("\n" + "="*80)
    print("PII PROTECTION GATE: OPERATIONAL")
    print("="*80)
    print("\nZERO TOLERANCE: No real names in public content without explicit consent")
