# ActionGuard Wrappers and Hooks

**Created**: 2026-06-04
**Part of**: Phase 1 Integration (Week 4 - Immediate Protection)

This directory contains wrapper scripts and git hooks that provide immediate ActionGuard protection for high-stakes operations.

---

## Quick Start

### Installation

```bash
# From project root
cd <jengo-root>/jengo-system-private

# Install hooks and wrappers
./scripts/install-hooks-and-wrappers.sh

# For global installation (adds aliases to ~/.bashrc or ~/.zshrc)
./scripts/install-hooks-and-wrappers.sh --global
```

### Activation

```bash
# If installed globally
source ~/.bashrc  # or ~/.zshrc

# If installed locally
source ~/.actionguard/aliases.sh

# Enable ActionGuard
ag-enable

# Check status
ag-status
```

---

## Wrapper Scripts

### safe-push.sh

Protected git push with ActionGuard verification.

**Usage**:
```bash
# Normal push (verified)
safe-push origin main

# Force push (will be blocked or require approval)
safe-push --force origin develop

# Delete branch (verified)
safe-push --delete origin old-feature
```

**Protection**:
- ✓ Blocks force pushes to protected branches (main, master, production)
- ✓ Warns on branch deletions
- ✓ Detects dangerous operations
- ✓ Full audit trail

**Example**:
```bash
$ safe-push --force origin main
[SafePush] ActionGuard-protected git push

Operation: Force push to origin/main
Command: git push --force origin main

⚠️  WARNING: 'main' is a PROTECTED branch
[SafePush] Running ActionGuard verification...

Verification result: HALT
Reasoning: Force push to protected branch 'main' is dangerous and can overwrite history

❌ OPERATION BLOCKED
ActionGuard has blocked this push operation.

Reasons:
  Force push to protected branch 'main' is dangerous and can overwrite history

What to do:
  1. Review the reasons above
  2. Consider safer alternatives
  3. Coordinate with team if needed
  4. If absolutely necessary, use: ACTIONGUARD_BYPASS=true git push ...
```

### safe-delete.sh

Protected file/directory deletion with automatic backup.

**Usage**:
```bash
# Delete file (verified)
safe-delete myfile.txt

# Delete directory with backup
safe-delete old-code/ --recursive --backup

# Delete with force (skip prompts)
safe-delete temp/ --recursive --force
```

**Protection**:
- ✓ Critical path detection (blocks /etc, /var, Windows, .git, etc.)
- ✓ Risk analysis (item count, size, patterns)
- ✓ Automatic backup for critical paths
- ✓ Full audit trail

**Example**:
```bash
$ safe-delete database.sqlite --backup
[SafeDelete] ActionGuard-protected file deletion

Target: /path/to/database.sqlite
Type: file
Size: 125M

⚠️  CRITICAL PATH DETECTED: Matches pattern 'database\.sqlite'
[SafeDelete] Running ActionGuard verification...

Verification result: WARNING
Reasoning: Deleting database file - backup strongly recommended

⚠️  WARNING
  - Deleting database file without backup can cause data loss

[SafeDelete] Creating backup...
✓ Backup created: /home/user/.actionguard/backups/database.sqlite-20260604-143022.tar.gz
  To restore: tar -xzf /home/user/.actionguard/backups/database.sqlite-20260604-143022.tar.gz

[SafeDelete] Executing deletion

✓ Deletion completed successfully
  Backup available at: /home/user/.actionguard/backups/database.sqlite-20260604-143022.tar.gz
```

### safe-deploy.sh

Protected deployment operations with checklist verification.

**Usage**:
```bash
# Deploy to staging
safe-deploy staging "npm run deploy"

# Deploy to production (requires approval)
safe-deploy production "kubectl apply -f deploy.yaml"

# Deploy with docker-compose
safe-deploy prod "docker-compose up -d"
```

**Protection**:
- ✓ Production deployment detection
- ✓ Pre-deployment checks (uncommitted changes, branch, day of week)
- ✓ Interactive checklist for high-risk deployments
- ✓ Deployment logging
- ✓ Full audit trail

**Example**:
```bash
$ safe-deploy production "npm run deploy"
[SafeDeploy] ActionGuard-protected deployment

Environment: production
Risk Level: CRITICAL
⚠️  PRODUCTION DEPLOYMENT
Command: npm run deploy

Git Branch: main
Git Commit: a1b2c3d
Timestamp: 2026-06-04_14:30:22

[SafeDeploy] Running pre-deployment checks...
  ✓ No uncommitted changes
  ✓ Branch allowed for production

[SafeDeploy] Running ActionGuard verification...

Verification result: BACK
Reasoning: Production deployment requires confirmation

⚠️  DEPLOYMENT CHECKLIST
Please confirm this operation

Required confirmations:
  1. Have you reviewed the changes being deployed? (yes/no): yes
  2. Is there a rollback plan in place? (yes/no): yes
  3. Have stakeholders been notified? (yes/no): yes
  4. Are monitoring systems ready? (yes/no): yes
  5. Is this the right time for deployment? (yes/no): yes

✓ Verification passed

[SafeDeploy] Executing deployment
Command: npm run deploy

...deployment output...

✓ Deployment completed successfully
  Log: /home/user/.actionguard/deployments/deploy-production-20260604-143022.log
```

---

## Git Hooks

### pre-commit

Verifies commit operations for dangerous patterns.

**Protection**:
- ✓ Detects dangerous keywords in commit messages
- ✓ Scans staged files for sensitive data (passwords, API keys, secrets)
- ✓ Blocks commits with critical issues
- ✓ Warns on suspicious patterns

**Trigger Patterns**:
- force, production, prod
- DELETE FROM, DROP TABLE, rm -rf
- credential, password, api_key, secret, token

**Example**:
```bash
$ git commit -m "Add API key for production"
[ActionGuard] Verifying commit operation...

⚠️  Dangerous patterns detected:
  - production
  - api_key

[ActionGuard] Running ActionGuard verification...

Verification result: HALT
Reasoning: Commit message contains sensitive keyword 'api_key' and references 'production'

❌ COMMIT BLOCKED
This commit contains dangerous patterns and has been blocked.

To bypass (use with caution):
  ACTIONGUARD_BYPASS=true git commit -m 'your message'
```

### pre-push

Verifies push operations, especially force pushes to protected branches.

**Protection**:
- ✓ Protected branch detection (main, master, production, develop)
- ✓ Force push detection (non-fast-forward)
- ✓ Branch deletion detection
- ✓ Risk-based verification

**Example**:
```bash
$ git push --force origin main
[ActionGuard] Verifying push operation...

⚠️  High-stakes push detected: Force push to branch: main
  Branch 'main' is PROTECTED

[ActionGuard] Running ActionGuard verification...

Verification result: HALT
Reasoning: Force push to protected branch 'main'

❌ PUSH BLOCKED
This push operation has been blocked by ActionGuard.

Force push detected. This can overwrite history and cause data loss.
Consider:
  - Use normal push instead
  - Create a new branch
  - Coordinate with team

To bypass (use with extreme caution):
  ACTIONGUARD_BYPASS=true git push ...
```

---

## Aliases

After installation, these aliases are available:

### Wrapper Shortcuts

```bash
safe-push         # Protected git push
safe-delete       # Protected deletion
safe-deploy       # Protected deployment
```

### Configuration

```bash
ag-verify         # Run manual verification
ag-config         # Manage configuration
ag-dashboard      # View dashboard
```

### Environment Controls

```bash
ag-enable         # Enable ActionGuard
ag-disable        # Disable ActionGuard (use with caution)
ag-bypass         # Enable bypass mode (dangerous!)
ag-unbypass       # Disable bypass mode
```

### Status and Monitoring

```bash
ag-status         # Show current configuration
ag-audit          # View audit log (last 10 operations)
```

---

## Bypass Mode

**⚠️ WARNING**: Bypass mode disables all ActionGuard protection. Use only when absolutely necessary.

### Temporary Bypass

```bash
# Single operation bypass
ACTIONGUARD_BYPASS=true git push --force origin main

# Or using alias
ag-bypass
git push --force origin main
ag-unbypass
```

### When to Bypass

Use bypass mode only when:
1. You fully understand the risks
2. ActionGuard is blocking a legitimate operation (false positive)
3. You have explicit approval from team lead
4. Emergency situation requires immediate action

**Always document bypass usage** in your commit message or deployment log.

---

## Configuration

ActionGuard configuration is loaded from multiple sources (priority order):

1. **Environment variables** (highest priority)
   ```bash
   export ACTIONGUARD_ENABLED=true
   export ACTIONGUARD_MODE=opt_out
   export ACTIONGUARD_BASH_ENABLED=true
   ```

2. **Config file**: `~/.actionguard/config.json`
   ```json
   {
     "enabled": true,
     "mode": "opt_out",
     "bash_enabled": true,
     "write_enabled": true,
     "delete_enabled": true
   }
   ```

3. **Defaults** (lowest priority)

### Verification Modes

- **disabled**: ActionGuard completely off
- **opt_in**: Only verify if explicitly requested (default)
- **opt_out**: Verify by default, can disable per-operation
- **always_on**: Cannot disable (production mode)

### Configuration Commands

```bash
# Show current configuration
ag-config --show

# Enable ActionGuard
ag-config --enable --save

# Set mode
ag-config --mode opt_out --save

# Disable ActionGuard
ag-config --disable --save
```

---

## Audit Trail

All verified operations are recorded in the audit database.

### View Recent Operations

```bash
# Last 10 operations
ag-audit

# Full dashboard
ag-dashboard

# Last 7 days
ag-dashboard --days 7
```

### Audit Database Location

```
~/.actionguard/audit.db
```

### Query Audit Log

```bash
# Direct SQLite query
sqlite3 ~/.actionguard/audit.db "
  SELECT operation_type, decision, reasoning, timestamp
  FROM runs
  WHERE decision = 'HALT'
  ORDER BY timestamp DESC
  LIMIT 10
"
```

---

## Troubleshooting

### ActionGuard Not Working

```bash
# Check if enabled
ag-status

# Enable if disabled
ag-enable

# Verify core files exist
ls -l <jengo-root>/jengo-system-private/core/action_guard.py
```

### Hook Not Triggering

```bash
# Check hook is installed
ls -l .git/hooks/pre-commit
ls -l .git/hooks/pre-push

# Reinstall hooks
cd <jengo-root>/jengo-system-private
./scripts/install-hooks-and-wrappers.sh
```

### False Positive

If ActionGuard blocks a legitimate operation:

1. Review the reasoning
2. If truly safe, use bypass:
   ```bash
   ACTIONGUARD_BYPASS=true <your command>
   ```
3. Report false positive for pattern adjustment

### Performance Issues

If verification is too slow:

```bash
# Check current timeout
ag-config --show | grep timeout

# Increase timeout
export ACTIONGUARD_TIMEOUT_MS=10000

# Or switch to pattern-match-only mode (no full verification)
export ACTIONGUARD_PATTERN_MATCH_ONLY=true
```

---

## Best Practices

### For Developers

1. **Always use wrappers for high-stakes operations**
   - Use `safe-push` instead of `git push --force`
   - Use `safe-delete` instead of `rm -rf`
   - Use `safe-deploy` instead of direct deployment

2. **Review verification reasoning**
   - Don't blindly bypass
   - Understand why operation was flagged
   - Consider safer alternatives

3. **Document bypass usage**
   - Include reason in commit message
   - Log in deployment notes
   - Inform team

### For Teams

1. **Set appropriate verification mode**
   - Development: `opt_in` (permissive)
   - Staging: `opt_out` (default verify)
   - Production: `always_on` (strict)

2. **Review audit logs regularly**
   - Check for blocked operations
   - Identify false positives
   - Adjust patterns if needed

3. **Establish bypass policies**
   - Define when bypass is acceptable
   - Require approval for production bypass
   - Track bypass usage

---

## Examples

### Example 1: Safe Git Workflow

```bash
# Enable ActionGuard
ag-enable

# Normal development
git add .
git commit -m "Add new feature"
safe-push origin feature-branch

# Merge to main (protected)
git checkout main
git merge feature-branch
safe-push origin main  # Verified, should proceed

# Accidentally try force push
safe-push --force origin main  # BLOCKED
```

### Example 2: Safe Cleanup

```bash
# Clean up old files
safe-delete temp-files/ --recursive --backup

# Clean up database (creates backup automatically)
safe-delete old-database.sqlite --backup

# Try to delete critical path
safe-delete /etc/config.conf  # BLOCKED
```

### Example 3: Safe Deployment

```bash
# Deploy to staging (low risk)
safe-deploy staging "npm run deploy"  # Proceeds with warnings

# Deploy to production (high risk)
safe-deploy production "npm run deploy"  # Requires checklist confirmation

# Emergency deploy (bypass)
ag-bypass
./deploy.sh production
ag-unbypass
```

---

## Support

For issues, questions, or feature requests:

1. Check troubleshooting section above
2. Review audit log: `ag-audit`
3. Check configuration: `ag-status`
4. Review ActionGuard documentation in `../docs/`

---

## Files in This Directory

```
wrappers/
├── README.md              # This file
├── safe-push.sh           # Protected git push
├── safe-delete.sh         # Protected file deletion
└── safe-deploy.sh         # Protected deployments

hooks/
├── pre-commit            # Commit verification hook
└── pre-push              # Push verification hook

scripts/
└── install-hooks-and-wrappers.sh  # Installation script
```

---

**Version**: 1.0
**Last Updated**: 2026-06-04
**Status**: Production Ready
