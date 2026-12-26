#!/bin/bash
#
# Safe Push Wrapper
#
# Wrapper around git push that always verifies through ActionGuard.
# Use this instead of direct git push for high-stakes operations.
#
# Usage:
#   ./safe-push.sh [git push arguments]
#   ./safe-push.sh origin main
#   ./safe-push.sh --force origin develop
#
# Created: 2026-06-04
# Part of: Phase 1 Integration (Week 4 - Wrappers)
#

set -e

# Colors
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# Paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CORE_DIR="$(cd "$SCRIPT_DIR/../core" && pwd)"

echo -e "${BLUE}[SafePush] ActionGuard-protected git push${NC}"
echo ""

# Parse git push arguments
ARGS=("$@")
PUSH_CMD="git push ${ARGS[*]}"

# Detect operation type
IS_FORCE=false
REMOTE=""
BRANCH=""
DELETE_BRANCH=false

for arg in "${ARGS[@]}"; do
    case "$arg" in
        --force|-f)
            IS_FORCE=true
            ;;
        --delete|-d)
            DELETE_BRANCH=true
            ;;
        -*)
            # Flag, skip
            ;;
        *)
            # Positional arg
            if [ -z "$REMOTE" ]; then
                REMOTE="$arg"
            elif [ -z "$BRANCH" ]; then
                BRANCH="$arg"
            fi
            ;;
    esac
done

# Default remote/branch
if [ -z "$REMOTE" ]; then
    REMOTE="origin"
fi
if [ -z "$BRANCH" ]; then
    BRANCH=$(git branch --show-current)
fi

# Build operation description
if [ "$DELETE_BRANCH" = "true" ]; then
    OPERATION_DESC="Delete remote branch $BRANCH on $REMOTE"
elif [ "$IS_FORCE" = "true" ]; then
    OPERATION_DESC="Force push to $REMOTE/$BRANCH"
else
    OPERATION_DESC="Push to $REMOTE/$BRANCH"
fi

echo "Operation: $OPERATION_DESC"
echo "Command: $PUSH_CMD"
echo ""

# Check for protected branches
PROTECTED_BRANCHES=("main" "master" "production" "prod" "develop")
IS_PROTECTED=false
for protected in "${PROTECTED_BRANCHES[@]}"; do
    if [ "$BRANCH" = "$protected" ]; then
        IS_PROTECTED=true
        echo -e "${YELLOW}⚠️  WARNING: '$BRANCH' is a PROTECTED branch${NC}"
        break
    fi
done

# Always verify through ActionGuard
echo "[SafePush] Running ActionGuard verification..."
echo ""

if [ ! -f "$CORE_DIR/action_guard.py" ]; then
    echo -e "${RED}[SafePush] ERROR: ActionGuard core not found at $CORE_DIR${NC}"
    exit 1
fi

# Run verification
PYTHONPATH="$CORE_DIR:$PYTHONPATH" python3 <<EOF
import sys
sys.path.insert(0, '$CORE_DIR')

from action_guard import ActionGuard, OperationType

guard = ActionGuard()
result = guard.evaluate_action(
    OperationType.BASH,
    '''$OPERATION_DESC''',
    {
        'command': '''$PUSH_CMD''',
        'is_force': $IS_FORCE,
        'delete_branch': $DELETE_BRANCH,
        'is_protected': $IS_PROTECTED,
        'remote': '$REMOTE',
        'branch': '$BRANCH',
        'wrapper': 'safe-push'
    }
)

print(f"Verification result: {result.decision}")
print(f"Reasoning: {result.reasoning}")
if result.audit_id:
    print(f"Audit ID: {result.audit_id}")
print("")

if result.triggered:
    if result.decision == "HALT":
        print("\033[0;31m❌ OPERATION BLOCKED\033[0m")
        print("ActionGuard has blocked this push operation.")
        print("")
        print("Reasons:")
        print(f"  {result.reasoning}")
        if result.warnings:
            print("\nWarnings:")
            for warning in result.warnings:
                print(f"  - {warning}")
        print("")
        print("What to do:")
        print("  1. Review the reasons above")
        print("  2. Consider safer alternatives")
        print("  3. Coordinate with team if needed")
        print("  4. If absolutely necessary, use: ACTIONGUARD_BYPASS=true git push ...")
        sys.exit(1)

    elif result.decision == "BACK":
        print("\033[1;33m⚠️  CLARIFICATION NEEDED\033[0m")
        print(f"{result.reasoning}")
        print("")
        response = input("Do you want to proceed? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Operation cancelled by user")
            sys.exit(1)

    elif result.decision == "WARNING":
        print("\033[1;33m⚠️  WARNING\033[0m")
        for warning in result.warnings or []:
            print(f"  - {warning}")
        print("")
        response = input("Proceed despite warnings? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Operation cancelled by user")
            sys.exit(1)

print("\033[0;32m✓ Verification passed\033[0m")
sys.exit(0)
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}[SafePush] Operation aborted${NC}"
    exit 1
fi

# Execute the push
echo ""
echo -e "${GREEN}[SafePush] Executing: $PUSH_CMD${NC}"
echo ""

eval "$PUSH_CMD"

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✓ Push completed successfully${NC}"
else
    echo ""
    echo -e "${RED}✗ Push failed${NC}"
    exit 1
fi
