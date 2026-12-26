#!/bin/bash
#
# Safe Deploy Wrapper
#
# Wrapper for deployment operations that verifies through ActionGuard.
# Especially important for production deployments.
#
# Usage:
#   ./safe-deploy.sh <environment> <command>
#   ./safe-deploy.sh production "npm run deploy"
#   ./safe-deploy.sh staging "kubectl apply -f deploy.yaml"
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

echo -e "${BLUE}[SafeDeploy] ActionGuard-protected deployment${NC}"
echo ""

# Parse arguments
if [ $# -lt 2 ]; then
    echo "Usage: $0 <environment> <command>"
    echo ""
    echo "Examples:"
    echo "  $0 production 'npm run deploy'"
    echo "  $0 staging 'kubectl apply -f deploy.yaml'"
    echo "  $0 prod 'docker-compose up -d'"
    exit 1
fi

ENVIRONMENT="$1"
DEPLOY_COMMAND="$2"

# Determine risk level
IS_PRODUCTION=false
case "$ENVIRONMENT" in
    production|prod|prd)
        IS_PRODUCTION=true
        RISK_LEVEL="CRITICAL"
        ;;
    staging|stage|stg)
        RISK_LEVEL="HIGH"
        ;;
    development|dev)
        RISK_LEVEL="MEDIUM"
        ;;
    test|testing)
        RISK_LEVEL="LOW"
        ;;
    *)
        RISK_LEVEL="UNKNOWN"
        ;;
esac

echo "Environment: $ENVIRONMENT"
echo "Risk Level: $RISK_LEVEL"
if [ "$IS_PRODUCTION" = "true" ]; then
    echo -e "${RED}⚠️  PRODUCTION DEPLOYMENT${NC}"
fi
echo "Command: $DEPLOY_COMMAND"
echo ""

# Get additional context
GIT_BRANCH=$(git branch --show-current 2>/dev/null || echo "unknown")
GIT_COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")
TIMESTAMP=$(date +%Y-%m-%d_%H:%M:%S)

echo "Git Branch: $GIT_BRANCH"
echo "Git Commit: $GIT_COMMIT"
echo "Timestamp: $TIMESTAMP"
echo ""

# Build operation description
OPERATION_DESC="Deploy to $ENVIRONMENT environment"
if [ "$GIT_BRANCH" != "unknown" ]; then
    OPERATION_DESC="$OPERATION_DESC (branch: $GIT_BRANCH, commit: $GIT_COMMIT)"
fi

# Pre-deployment checks
echo "[SafeDeploy] Running pre-deployment checks..."

# Check 1: Uncommitted changes
if git diff --quiet 2>/dev/null; then
    echo "  ✓ No uncommitted changes"
else
    echo -e "  ${YELLOW}⚠️  Warning: Uncommitted changes detected${NC}"
fi

# Check 2: Branch check for production
if [ "$IS_PRODUCTION" = "true" ]; then
    ALLOWED_PROD_BRANCHES=("main" "master" "production")
    BRANCH_ALLOWED=false
    for allowed in "${ALLOWED_PROD_BRANCHES[@]}"; do
        if [ "$GIT_BRANCH" = "$allowed" ]; then
            BRANCH_ALLOWED=true
            break
        fi
    done

    if [ "$BRANCH_ALLOWED" = "true" ]; then
        echo "  ✓ Branch allowed for production"
    else
        echo -e "  ${RED}⚠️  WARNING: Deploying to production from branch '$GIT_BRANCH'${NC}"
    fi
fi

# Check 3: Friday deployment check
DAY_OF_WEEK=$(date +%u)  # 1=Monday, 5=Friday
if [ "$IS_PRODUCTION" = "true" ] && [ "$DAY_OF_WEEK" -ge 5 ]; then
    echo -e "  ${YELLOW}⚠️  Friday/weekend production deployment${NC}"
fi

echo ""

# ActionGuard verification
echo "[SafeDeploy] Running ActionGuard verification..."
echo ""

if [ ! -f "$CORE_DIR/action_guard.py" ]; then
    echo -e "${RED}[SafeDeploy] ERROR: ActionGuard core not found at $CORE_DIR${NC}"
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
        'command': '''$DEPLOY_COMMAND''',
        'environment': '$ENVIRONMENT',
        'is_production': $IS_PRODUCTION,
        'risk_level': '$RISK_LEVEL',
        'git_branch': '$GIT_BRANCH',
        'git_commit': '$GIT_COMMIT',
        'day_of_week': $DAY_OF_WEEK,
        'wrapper': 'safe-deploy'
    }
)

print(f"Verification result: {result.decision}")
print(f"Reasoning: {result.reasoning}")
if result.audit_id:
    print(f"Audit ID: {result.audit_id}")
print("")

if result.triggered:
    if result.decision == "HALT":
        print("\033[0;31m❌ DEPLOYMENT BLOCKED\033[0m")
        print("ActionGuard has blocked this deployment.")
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
        print("  2. Verify deployment is safe")
        print("  3. Ensure rollback plan exists")
        print("  4. Coordinate with team")
        print("  5. If approved: ACTIONGUARD_BYPASS=true ./safe-deploy.sh ...")
        sys.exit(1)

    elif result.decision == "BACK":
        print("\033[1;33m⚠️  DEPLOYMENT CHECKLIST\033[0m")
        print(f"{result.reasoning}")
        print("")
        print("Required confirmations:")
        questions = [
            "Have you reviewed the changes being deployed?",
            "Is there a rollback plan in place?",
            "Have stakeholders been notified?",
            "Are monitoring systems ready?",
            "Is this the right time for deployment?"
        ]
        for i, question in enumerate(questions, 1):
            response = input(f"  {i}. {question} (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print(f"\nDeployment cancelled at question {i}")
                sys.exit(1)

    elif result.decision == "WARNING":
        print("\033[1;33m⚠️  DEPLOYMENT WARNINGS\033[0m")
        for warning in result.warnings or []:
            print(f"  - {warning}")
        print("")
        response = input("Proceed despite warnings? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Deployment cancelled by user")
            sys.exit(1)

print("\033[0;32m✓ Verification passed\033[0m")
sys.exit(0)
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}[SafeDeploy] Deployment aborted${NC}"
    exit 1
fi

# Execute deployment
echo ""
echo -e "${GREEN}[SafeDeploy] Executing deployment${NC}"
echo -e "${GREEN}Command: $DEPLOY_COMMAND${NC}"
echo ""

# Log deployment
LOG_DIR="$HOME/.actionguard/deployments"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/deploy-$ENVIRONMENT-$(date +%Y%m%d-%H%M%S).log"

{
    echo "=========================================="
    echo "Deployment Log"
    echo "=========================================="
    echo "Environment: $ENVIRONMENT"
    echo "Command: $DEPLOY_COMMAND"
    echo "Git Branch: $GIT_BRANCH"
    echo "Git Commit: $GIT_COMMIT"
    echo "Timestamp: $TIMESTAMP"
    echo "=========================================="
    echo ""

    eval "$DEPLOY_COMMAND" 2>&1

    DEPLOY_EXIT_CODE=$?

    echo ""
    echo "=========================================="
    if [ $DEPLOY_EXIT_CODE -eq 0 ]; then
        echo "Status: SUCCESS"
    else
        echo "Status: FAILED (exit code: $DEPLOY_EXIT_CODE)"
    fi
    echo "=========================================="

    exit $DEPLOY_EXIT_CODE
} | tee "$LOG_FILE"

DEPLOY_RESULT=${PIPESTATUS[0]}

echo ""
if [ $DEPLOY_RESULT -eq 0 ]; then
    echo -e "${GREEN}✓ Deployment completed successfully${NC}"
    echo "  Log: $LOG_FILE"
else
    echo -e "${RED}✗ Deployment failed${NC}"
    echo "  Log: $LOG_FILE"
    exit 1
fi
