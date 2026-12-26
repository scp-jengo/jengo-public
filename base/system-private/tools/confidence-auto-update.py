#!/usr/bin/env python3
"""
Automatic Confidence Update Hook

Automatically updates confidence after task completion.
Integrates with:
- Git commits (extract domain from commit message)
- ClickUp task completion (domain from board/task type)
- Manual logging (direct API)

This is the CONTINUOUS SELF-IMPROVEMENT ENGINE - confidence grows through proof, not claims.
"""

import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

# Import the confidence system
sys.path.insert(0, str(Path(__file__).parent))
from confidence_self_improvement import ConfidenceSelfImprovement, TaskOutcome


def parse_commit_message(commit_msg: str) -> dict:
    """
    Extract domain and success from commit message.

    Patterns:
    - "feat(python): Add confidence system" → coding.python, success
    - "fix(csharp): Resolve compilation error" → coding.csharp, success
    - "deploy(iis): Deploy to production" → deployment.iis, success
    - "test(typescript): Fix failing tests" → coding.typescript, depends on "Fix" vs "Add"
    """
    import re

    # Pattern: type(domain): message
    pattern = r'^(\w+)\(([^)]+)\):\s*(.+)$'
    match = re.match(pattern, commit_msg)

    if not match:
        return None

    commit_type, raw_domain, message = match.groups()

    # Map commit type to success
    success_types = {'feat', 'add', 'implement', 'deploy', 'update', 'enhance'}
    failure_types = {'fix', 'debug', 'revert', 'hotfix'}

    if commit_type.lower() in success_types:
        success = True
    elif commit_type.lower() in failure_types:
        success = False  # Fix means there was a problem
    else:
        success = True  # Default to success

    # Map domain to category.subcategory
    domain_map = {
        'python': 'coding.python',
        'csharp': 'coding.csharp',
        'c#': 'coding.csharp',
        'typescript': 'coding.typescript',
        'ts': 'coding.typescript',
        'sql': 'coding.sql',
        'powershell': 'coding.powershell',
        'ps': 'coding.powershell',
        'iis': 'deployment.iis',
        'ssh': 'deployment.ssh',
        'docker': 'deployment.docker',
        'kubernetes': 'deployment.kubernetes',
        'k8s': 'deployment.kubernetes',
        'github': 'collaboration.github',
        'clickup': 'collaboration.clickup',
    }

    domain = domain_map.get(raw_domain.lower(), f'other.{raw_domain}')

    return {
        'domain': domain,
        'success': success,
        'commit_type': commit_type,
        'message': message
    }


def estimate_stakes(domain: str, commit_type: str, message: str) -> int:
    """
    Estimate stakes (0-10) from commit metadata.

    High stakes indicators:
    - "production", "deploy", "release" → 8-10
    - "critical", "urgent", "hotfix" → 7-9
    - "fix", "bug" → 5-7
    - "feat", "add" → 3-5
    - "refactor", "test", "docs" → 1-3
    """
    stakes = 3  # Default moderate

    message_lower = message.lower()

    # Production/deployment = high stakes
    if any(word in message_lower for word in ['production', 'deploy', 'release', 'live']):
        stakes = 9

    # Critical/urgent = high stakes
    elif any(word in message_lower for word in ['critical', 'urgent', 'hotfix', 'security']):
        stakes = 8

    # Bug fix = moderate-high stakes
    elif commit_type.lower() in ['fix', 'debug', 'hotfix']:
        stakes = 6

    # New feature = moderate stakes
    elif commit_type.lower() in ['feat', 'add', 'implement']:
        stakes = 4

    # Maintenance = low stakes
    elif commit_type.lower() in ['refactor', 'test', 'docs', 'style']:
        stakes = 2

    return stakes


def log_task_outcome(
    domain: str,
    success: bool,
    stakes: int = 5,
    confidence_predicted: float = 0.5,
    verification_performed: bool = False,
    learning: str = None
) -> dict:
    """
    Log a task outcome and update confidence.

    Returns the confidence update result.
    """
    system = ConfidenceSelfImprovement()

    outcome = TaskOutcome(
        domain=domain,
        success=success,
        stakes=stakes,
        confidence_predicted=confidence_predicted,
        verification_performed=verification_performed,
        timestamp=datetime.now().isoformat(),
        learning_extracted=learning
    )

    # Update track record
    result = system.update_track_record(outcome)

    # Integrate with kaizen (generate signals)
    kaizen_signals = system.integrate_with_kaizen(outcome)

    # Return full result
    result['kaizen_signals'] = len(kaizen_signals)

    return result


def update_from_git_commit(commit_msg: str) -> dict:
    """
    Update confidence from a git commit message.

    Returns the update result or None if commit doesn't match pattern.
    """
    parsed = parse_commit_message(commit_msg)

    if not parsed:
        return {'error': 'Commit message does not match pattern type(domain): message'}

    domain = parsed['domain']
    success = parsed['success']
    stakes = estimate_stakes(domain, parsed['commit_type'], parsed['message'])

    # Commits are implicitly verified (code review + tests)
    verification_performed = True

    result = log_task_outcome(
        domain=domain,
        success=success,
        stakes=stakes,
        confidence_predicted=0.8,  # Default prediction
        verification_performed=verification_performed,
        learning=f"Commit: {parsed['message']}"
    )

    result['parsed'] = parsed
    result['stakes'] = stakes

    return result


def update_from_clickup_task(task_data: dict) -> dict:
    """
    Update confidence from a ClickUp task completion.

    Expected task_data format:
    {
        "board": "PersonalityTest",
        "task_name": "Fix PostgreSQL connection",
        "status": "done",
        "tags": ["backend", "database"]
    }
    """
    # Map ClickUp boards/tags to domains
    board_map = {
        'PersonalityTest': 'coding.csharp',
        'MastermindGroupAI': 'coding.typescript',
        'LeadManager': 'coding.csharp',
        'CodeHub': 'coding.typescript',
        'Hazina': 'coding.csharp',
        'DataDrivenAI': 'coding.csharp',
    }

    tag_map = {
        'backend': 'coding.csharp',
        'frontend': 'coding.typescript',
        'database': 'coding.sql',
        'deployment': 'deployment.iis',
        'infrastructure': 'deployment.ssh',
    }

    # Determine domain
    board = task_data.get('board', '')
    tags = task_data.get('tags', [])

    domain = board_map.get(board, 'other.unknown')

    # Override with tag if more specific
    for tag in tags:
        if tag in tag_map:
            domain = tag_map[tag]
            break

    # Status determines success
    status = task_data.get('status', '').lower()
    success = status in ['done', 'testing', 'complete']

    # Default moderate stakes
    stakes = 5

    result = log_task_outcome(
        domain=domain,
        success=success,
        stakes=stakes,
        confidence_predicted=0.7,
        verification_performed=False,  # ClickUp tasks vary
        learning=f"Task: {task_data.get('task_name', 'Unknown')}"
    )

    return result


def main():
    """CLI for automatic confidence updates"""
    parser = argparse.ArgumentParser(description='Automatic Confidence Update')

    subparsers = parser.add_subparsers(dest='command', help='Update source')

    # Git commit
    git_parser = subparsers.add_parser('git', help='Update from git commit')
    git_parser.add_argument('message', help='Commit message')

    # Manual log
    manual_parser = subparsers.add_parser('manual', help='Manual logging')
    manual_parser.add_argument('domain', help='Domain (e.g., coding.python)')
    manual_parser.add_argument('--success', action='store_true', help='Task succeeded')
    manual_parser.add_argument('--failure', action='store_true', help='Task failed')
    manual_parser.add_argument('--stakes', type=int, default=5, help='Stakes 0-10')
    manual_parser.add_argument('--verified', action='store_true', help='Verification performed')
    manual_parser.add_argument('--learning', help='Learning extracted')

    # ClickUp task
    clickup_parser = subparsers.add_parser('clickup', help='Update from ClickUp task')
    clickup_parser.add_argument('--board', required=True, help='Board name')
    clickup_parser.add_argument('--task', required=True, help='Task name')
    clickup_parser.add_argument('--status', default='done', help='Task status')
    clickup_parser.add_argument('--tags', nargs='*', default=[], help='Task tags')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Execute command
    if args.command == 'git':
        result = update_from_git_commit(args.message)

    elif args.command == 'manual':
        if args.success == args.failure:
            print("Error: Specify exactly one of --success or --failure")
            return

        result = log_task_outcome(
            domain=args.domain,
            success=args.success,
            stakes=args.stakes,
            confidence_predicted=0.7,
            verification_performed=args.verified,
            learning=args.learning
        )

    elif args.command == 'clickup':
        task_data = {
            'board': args.board,
            'task_name': args.task,
            'status': args.status,
            'tags': args.tags
        }
        result = update_from_clickup_task(task_data)

    # Output result
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
