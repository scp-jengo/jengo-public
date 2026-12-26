#!/bin/bash
#
# Safe Delete Wrapper
#
# Wrapper around rm/file deletion that always verifies through ActionGuard.
# Provides automatic backup capability and critical path protection.
#
# Usage:
#   ./safe-delete.sh <path> [--recursive] [--force] [--backup]
#   ./safe-delete.sh myfile.txt
#   ./safe-delete.sh old-code/ --recursive --backup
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
BACKUP_DIR="$HOME/.actionguard/backups"

echo -e "${BLUE}[SafeDelete] ActionGuard-protected file deletion${NC}"
echo ""

# Parse arguments
TARGET_PATH=""
RECURSIVE=false
FORCE=false
CREATE_BACKUP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --recursive|-r)
            RECURSIVE=true
            shift
            ;;
        --force|-f)
            FORCE=true
            shift
            ;;
        --backup|-b)
            CREATE_BACKUP=true
            shift
            ;;
        -*)
            echo "Unknown option: $1"
            exit 1
            ;;
        *)
            if [ -z "$TARGET_PATH" ]; then
                TARGET_PATH="$1"
            fi
            shift
            ;;
    esac
done

if [ -z "$TARGET_PATH" ]; then
    echo "Usage: $0 <path> [--recursive] [--force] [--backup]"
    exit 1
fi

# Resolve to absolute path
TARGET_PATH=$(realpath "$TARGET_PATH" 2>/dev/null || echo "$TARGET_PATH")

# Check if exists
if [ ! -e "$TARGET_PATH" ]; then
    echo -e "${RED}ERROR: Path does not exist: $TARGET_PATH${NC}"
    exit 1
fi

# Determine if file or directory
if [ -d "$TARGET_PATH" ]; then
    ITEM_TYPE="directory"
    ITEM_COUNT=$(find "$TARGET_PATH" -type f | wc -l)
    TOTAL_SIZE=$(du -sh "$TARGET_PATH" | cut -f1)
else
    ITEM_TYPE="file"
    ITEM_COUNT=1
    TOTAL_SIZE=$(du -sh "$TARGET_PATH" | cut -f1)
fi

echo "Target: $TARGET_PATH"
echo "Type: $ITEM_TYPE"
if [ "$ITEM_TYPE" = "directory" ]; then
    echo "Contains: $ITEM_COUNT files"
fi
echo "Size: $TOTAL_SIZE"
echo ""

# Build operation description
OPERATION_DESC="Delete $ITEM_TYPE: $TARGET_PATH"
if [ "$ITEM_TYPE" = "directory" ]; then
    OPERATION_DESC="$OPERATION_DESC (containing $ITEM_COUNT files, $TOTAL_SIZE)"
fi

# Check for critical patterns in path
CRITICAL_PATTERNS=(
    "^/etc"
    "^/var"
    "^/usr"
    "^C:\\\\Windows"
    "^C:\\\\Program Files"
    "\\.git$"
    "node_modules$"
    "database\\.sqlite"
    "production"
    "prod"
)

IS_CRITICAL=false
for pattern in "${CRITICAL_PATTERNS[@]}"; do
    if echo "$TARGET_PATH" | grep -Eq "$pattern"; then
        IS_CRITICAL=true
        echo -e "${RED}⚠️  CRITICAL PATH DETECTED: Matches pattern '$pattern'${NC}"
        break
    fi
done

# Always verify through ActionGuard
echo "[SafeDelete] Running ActionGuard verification..."
echo ""

if [ ! -f "$CORE_DIR/action_guard.py" ]; then
    echo -e "${RED}[SafeDelete] ERROR: ActionGuard core not found at $CORE_DIR${NC}"
    exit 1
fi

# Run verification
PYTHONPATH="$CORE_DIR:$PYTHONPATH" python3 <<EOF
import sys
sys.path.insert(0, '$CORE_DIR')

from action_guard import ActionGuard, OperationType

guard = ActionGuard()
result = guard.evaluate_action(
    OperationType.DELETE,
    '''$OPERATION_DESC''',
    {
        'path': '''$TARGET_PATH''',
        'type': '$ITEM_TYPE',
        'item_count': $ITEM_COUNT,
        'size': '''$TOTAL_SIZE''',
        'recursive': $RECURSIVE,
        'force': $FORCE,
        'is_critical': $IS_CRITICAL,
        'backup': $CREATE_BACKUP,
        'wrapper': 'safe-delete'
    }
)

print(f"Verification result: {result.decision}")
print(f"Reasoning: {result.reasoning}")
if result.audit_id:
    print(f"Audit ID: {result.audit_id}")
print("")

if result.triggered:
    if result.decision == "HALT":
        print("\033[0;31m❌ DELETION BLOCKED\033[0m")
        print("ActionGuard has blocked this deletion operation.")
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
        print("  2. Consider if deletion is necessary")
        print("  3. Use --backup flag to create backup first")
        print("  4. If absolutely necessary: ACTIONGUARD_BYPASS=true rm ...")
        sys.exit(1)

    elif result.decision == "BACK":
        print("\033[1;33m⚠️  CLARIFICATION NEEDED\033[0m")
        print(f"{result.reasoning}")
        print("")
        response = input("Do you want to proceed with deletion? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Operation cancelled by user")
            sys.exit(1)

    elif result.decision == "WARNING":
        print("\033[1;33m⚠️  WARNING\033[0m")
        for warning in result.warnings or []:
            print(f"  - {warning}")
        print("")
        if not $FORCE:
            response = input("Proceed despite warnings? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print("Operation cancelled by user")
                sys.exit(1)

print("\033[0;32m✓ Verification passed\033[0m")
sys.exit(0)
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}[SafeDelete] Operation aborted${NC}"
    exit 1
fi

# Create backup if requested
if [ "$CREATE_BACKUP" = "true" ] || [ "$IS_CRITICAL" = "true" ]; then
    echo ""
    echo -e "${BLUE}[SafeDelete] Creating backup...${NC}"

    mkdir -p "$BACKUP_DIR"
    TIMESTAMP=$(date +%Y%m%d-%H%M%S)
    BACKUP_NAME="$(basename "$TARGET_PATH")-$TIMESTAMP.tar.gz"
    BACKUP_PATH="$BACKUP_DIR/$BACKUP_NAME"

    tar -czf "$BACKUP_PATH" -C "$(dirname "$TARGET_PATH")" "$(basename "$TARGET_PATH")"

    echo -e "${GREEN}✓ Backup created: $BACKUP_PATH${NC}"
    echo "  To restore: tar -xzf $BACKUP_PATH"
fi

# Execute the deletion
echo ""
echo -e "${GREEN}[SafeDelete] Executing deletion${NC}"
echo ""

if [ "$ITEM_TYPE" = "directory" ]; then
    if [ "$RECURSIVE" = "true" ]; then
        rm -rf "$TARGET_PATH"
    else
        rmdir "$TARGET_PATH"
    fi
else
    rm "$TARGET_PATH"
fi

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✓ Deletion completed successfully${NC}"
    if [ "$CREATE_BACKUP" = "true" ] || [ "$IS_CRITICAL" = "true" ]; then
        echo "  Backup available at: $BACKUP_PATH"
    fi
else
    echo ""
    echo -e "${RED}✗ Deletion failed${NC}"
    exit 1
fi
