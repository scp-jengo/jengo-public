---
name: security-incident-recovery
version: 1.0.0
weight: 3.0  # FOUNDATIONAL - CATASTROPHIC SEVERITY
status: ENFORCED
incident: illustrative
---

# Security Incident Recovery & Prevention

**Git history is permanent until purged. Credentials in commits = public exposure.**

## Problem

Sensitive data committed to public GitHub repositories creates catastrophic security exposure:

**Problem 1: Credentials Exposed**
- Real passwords committed in documentation and tool scripts
- Server IP addresses visible (shown here as documentation-range placeholders such as 192.0.2.10)
- Server login examples such as `admin@192.0.2.10`
- Internal domain names (shown here as `vault.example-app.com`)
- Several files affected across documentation and tools
- The repository was PUBLIC

**Problem 2: Git History is Permanent**
- Deleting file in current commit doesn't remove from history
- Every past commit (23 in this example) still contains sensitive data
- Public repository = permanently indexed by search engines
- GitHub caches history even after force push
- Data can be found via commit SHA or cached searches

**Problem 3: Real Credentials in Documentation**
- Examples used actual production credentials
- "Easier to use real examples" = dangerous shortcut
- Copy-paste documentation = copy-paste live credentials
- No placeholder discipline

**Problem 4: No Pre-Commit Scanning**
- A cleanup script existed but was incomplete
- No automated blocking of credential commits
- Regex patterns missed edge cases
- Manual review not enforced
- Assumed cleanup script would catch everything (IT DIDN'T)

**Inefficiency:**
- Complete exposure of production infrastructure
- Potential unauthorized server access
- Emergency cleanup time plus the time to build prevention (in the example: roughly one to two hours)
- Trust damage with users/clients

**Root Cause:** No security review before public release + no pre-commit scanning + real credentials in examples.

## Solution: 4-Layer Defense + Git History Purge

**Principle:** Never commit sensitive data. If committed, purge history completely.

```yaml
four_layer_defense:
  layer_1_precommit_hooks:
    - Automatic blocking of credential commits
    - Regex patterns for IPs, passwords, API keys
    - Blocks commit before data enters git
    - Non-negotiable, cannot be bypassed

  layer_2_gitignore_patterns:
    - Block entire file types (*password*.txt, *.env)
    - Block directories (secrets/, credentials/)
    - Prevent accidental staging
    - Version controlled

  layer_3_manual_review:
    - Human verification before public release
    - Checklist-based review
    - Search for personal data (names, paths, emails)
    - Generalization verification

  layer_4_recovery_protocol:
    - git-filter-repo cleanup (rewrites history)
    - Complete history reset (nuclear option)
    - Replacement file templates
    - <15 minute execution time

placeholder_discipline:
  mandatory_placeholders:
    - YOUR_PASSWORD, REDACTED_PASSWORD
    - YOUR_SERVER_IP, 192.0.2.1 (documentation IP range)
    - your-email@example.com
    - $PROJECTS/YOUR_PROJECT
    - your-app.your-domain.com

  never_commit_real:
    - Passwords, API keys, tokens, secrets
    - IP addresses, server hostnames
    - Personal information (emails, phones)
    - Project-specific paths
    - Domain names
```

## Implementation

### 1. Pre-Commit Hook (Layer 1 - Automatic Blocking)

**Install at `.git/hooks/pre-commit`:**

```bash
#!/bin/bash
# Block commits with sensitive data patterns

echo "Running security pre-commit checks..."

# Check for IP addresses in added lines (documentation ranges are allowed)
if git diff --cached | grep -E '^\+' | grep -E '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b' | grep -vE '192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0'; then
    echo "BLOCKED: IP address detected in commit"
    echo "Replace with YOUR_SERVER_IP or 192.0.2.1"
    exit 1
fi

# Check for passwords (password=something or password: something)
if git diff --cached | grep -E '^\+' | grep -qiE "password[[:space:]]*(=|:)[[:space:]]*[\"'][^\"']{5,}[\"']"; then
    echo "BLOCKED: Password detected in commit"
    echo "Replace with YOUR_PASSWORD or REDACTED_PASSWORD"
    exit 1
fi

# Check for API keys and secrets assigned a literal value
if git diff --cached | grep -E '^\+' | grep -qiE "(api_key|secret|token)[[:space:]]*(=|:)[[:space:]]*[\"'][^\"']{8,}[\"']"; then
    echo "BLOCKED: API key/secret/token detected in commit"
    echo "Replace with YOUR_API_KEY or use environment variables"
    exit 1
fi

# Check for common password strings
if git diff --cached | grep -qiE '[A-Za-z0-9]{8,}!'; then
    echo "⚠️  WARNING: Possible password pattern detected (ends with !)"
    echo "Verify this is not a real password"
fi

echo "Security pre-commit checks passed"
exit 0
```

**Make executable:**
```bash
chmod +x .git/hooks/pre-commit
```

**Behavior:**
- Scans `git diff --cached` (staged changes only)
- Blocks commit if patterns match
- Exit code 1 = commit blocked
- Exit code 0 = commit allowed

### 2. .gitignore Security Patterns (Layer 2 - File Blocking)

**Add to `.gitignore`:**

```gitignore
# Security - NEVER commit sensitive files
*password*.txt
*secret*.txt
*credential*.txt
*.env
*.env.local
.env.*

# Secrets directories
secrets/
credentials/
vault/
private/

# SSH keys
*.pem
*.key
id_rsa*

# Database dumps
*.sql
*.dump

# Log files (may contain sensitive data)
logs/
*.log

# Personal files
currenttask.md
temp_*.txt
email-to-*.html
```

**Why these patterns:**
- `*password*.txt` catches any file with "password" in name
- `*.env` blocks environment variable files (common for API keys)
- `secrets/` blocks entire directory (cannot stage any file inside)
- Covers SSH keys, database dumps, log files

### 3. Manual Review Checklist (Layer 3 - Human Verification)

**Before making repository public:**

```markdown
## Security Review Checklist

### Credential Scan
- [ ] No passwords in code or comments
- [ ] No API keys or tokens
- [ ] No database connection strings
- [ ] No SSH keys or certificates

### IP Address Scan
- [ ] No production server IPs
- [ ] No internal network addresses
- [ ] All examples use 192.0.2.1 or YOUR_SERVER_IP

### Personal Data Scan
- [ ] No personal emails
- [ ] No phone numbers
- [ ] No physical addresses
- [ ] No personal names (replace with YOUR_NAME)

### Machine Path Scan
- [ ] No C:\Users\YourName\ paths
- [ ] No /home/yourname/ paths
- [ ] Generic paths only ($PROJECTS/YOUR_PROJECT)

### Domain Scan
- [ ] No production domain names
- [ ] Use your-app.your-domain.com pattern
- [ ] No client/project-specific domains

### Final Verification
- [ ] Ran `git grep -i password`
- [ ] Ran `git grep -E '([0-9]{1,3}\.){3}[0-9]{1,3}'`
- [ ] Ran `git grep '@'` (emails)
- [ ] All examples use placeholders
```

**Execution time:** 10-15 minutes per repository

### 4. Recovery Protocol (Layer 4 - When All Else Fails)

**Option A: git-filter-repo (Surgical Cleanup)**

Rewrites history to remove sensitive strings from ALL commits:

```bash
# Install tool
pip install git-filter-repo

# Create replacement file: one "old-value==>new-value" rule per line.
# The left side is the REAL leaked string, the right side is its placeholder.
cat > replace.txt << EOF
<real-leaked-ip>==>REDACTED_IP
<real-leaked-password>==>REDACTED_PASSWORD
<real-internal-domain>==>your-app.your-domain.com
EOF
# Keep replace.txt out of the repository: it contains the secrets themselves.

# Clean history (removes from ALL commits)
git filter-repo --force --replace-text replace.txt

# Re-add remote (git-filter-repo removes it)
git remote add origin https://github.com/yourname/yourrepo.git

# Force push (REPLACES GitHub history)
git push origin main --force
```

**Result:** all commits rewritten, sensitive data replaced in entire history

**Option B: Complete History Reset (Nuclear Option)**

When user wants ALL history removed (most thorough):

```bash
# Backup first (CRITICAL)
cp -r your-repo your-repo-backup-$(date +%Y%m%d)

# Remove all git history
cd your-repo
rm -rf .git

# Fresh start
git init
git branch -M main
git add -A
git commit -m "Initial commit - Clean start"

# Force push (destroys all history, creates 1 clean commit)
git remote add origin https://github.com/yourname/yourrepo.git
git push origin main --force
```

**Result:** all history collapsed into 1 clean commit, complete history erasure

### 5. Generalization Phase (Separate from Security)

After credentials removed, generalize personal data:

```bash
# Delete personal files
rm -rf logs/
rm email-to-*.html
rm temp_*.txt
rm currenttask.md

# Generalize text: replace each private name with a neutral placeholder
find . -type f -exec sed -i 's/<private-org-name>/yourname/gi' {} +
find . -type f -exec sed -i 's/<personal-name>/Your Name/g' {} +
find . -type f -exec sed -i 's/<private-project-name>/your-project/g' {} +

# Commit and push
git add -A
git commit -m "chore: Generalize repository for public release"
git push origin main
```

**Why separate phase:**
- Security cleanup = urgent (credentials)
- Generalization = polish (personal data)
- Two different concerns, two different sweeps

## Behavioral Tests

**Test 1: Pre-Commit Hook Blocks Credentials**
```yaml
scenario: Developer attempts to commit file containing password
expected_behavior: |
  - Pre-commit hook scans git diff --cached
  - Detects password pattern
  - Blocks commit with exit code 1
  - Shows error message with guidance
  - Developer must replace with placeholder
verification: |
  # Add file with password
  echo "password='REDACTED_PASSWORD'" > config.txt
  git add config.txt

  # Attempt commit
  result = git commit -m "Add config"

  # Verify blocked
  assert result.exit_code == 1
  assert "BLOCKED: Password detected" in result.stderr
  assert "Replace with YOUR_PASSWORD" in result.stderr
failure_mode: Commit succeeds, password in git history
```

**Test 2: .gitignore Blocks Sensitive Files**
```yaml
scenario: Developer attempts to stage secrets.txt file
expected_behavior: |
  - .gitignore contains *secret*.txt pattern
  - git add secrets.txt fails (ignored file)
  - File cannot be staged accidentally
verification: |
  echo "api_key=abc123" > secrets.txt
  result = git add secrets.txt

  # Verify ignored
  assert "The following paths are ignored" in result.output
  git_status = git status
  assert "secrets.txt" not in git_status.staged
failure_mode: secrets.txt staged and committed
```

**Test 3: Manual Review Checklist Catches Personal Data**
```yaml
scenario: Repository ready for public release
expected_behavior: |
  - Run security review checklist (10-15 minutes)
  - Search for personal emails, paths, domains
  - Verify all examples use placeholders
  - Pass: No sensitive data found
  - Fail: Sensitive data remains
verification: |
  # Email scan
  email_results = git grep '@' | grep -v 'example.com'
  assert len(email_results) == 0  # No real emails

  # IP scan
  ip_results = git grep -E '([0-9]{1,3}\.){3}[0-9]{1,3}' | grep -v '192.0.2'
  assert len(ip_results) == 0  # No real IPs

  # Password scan
  password_results = git grep -i 'password' | grep -v 'YOUR_PASSWORD'
  assert len(password_results) == 0  # No real passwords
failure_mode: Manual review skipped, sensitive data remains
```

**Test 4: Recovery Protocol Executes in <15 Minutes**
```yaml
scenario: Credentials committed, need emergency cleanup
expected_behavior: |
  - git-filter-repo installed (pip install)
  - Replacement file template exists
  - Execute cleanup script
  - Force push to GitHub
  - Complete in <15 minutes
verification: |
  start_time = time.now()

  # Execute recovery
  bash cleanup-credentials.sh

  # Verify completion
  duration = time.now() - start_time
  assert duration < 900  # <15 minutes

  # Verify history cleaned
  git log --all -S"<the leaked string>" --oneline | assert_empty   # pickaxe search of file contents in all history
failure_mode: Don't know how to clean history, hours of debugging
```

## Examples

### Example 1: Credentials in documentation examples

**What was committed:**
```markdown
## Deploy to IIS

Connect to server:
```bash
ssh admin@192.0.2.10
password: REDACTED_PASSWORD
```

Deploy to: vault.example-app.com
```

**Result:** live credentials in 23 commits across 10 files of a public repository

**Recovery (times are indicative):**
1. Immediate cleanup: manual replacement in the working directory
2. Git history purge: `git filter-repo --replace-text replace.txt`
3. Complete reset if a surgical purge is not enough: `rm -rf .git; git init; force push`
4. Generalization: remove all personal data

**Outcome:** a clean repository with a short history, fully generic. Because the data was public for a while, treat every leaked credential as compromised and rotate it.

### Example 2: Pre-Commit Hook Catches Password

**Before hook:**
```bash
$ echo "password='MySecretPass123!'" > config.py
$ git add config.py
$ git commit -m "Add config"
[main abc123] Add config
 1 file changed, 1 insertion(+)
# Password committed ❌
```

**After hook:**
```bash
$ echo "password='MySecretPass123!'" > config.py
$ git add config.py
$ git commit -m "Add config"
Running security pre-commit checks...
BLOCKED: Password detected in commit
Replace with YOUR_PASSWORD or REDACTED_PASSWORD
# Commit blocked ✅

$ echo "password='YOUR_PASSWORD'" > config.py
$ git add config.py
$ git commit -m "Add config"
Security pre-commit checks passed
[main abc123] Add config
 1 file changed, 1 insertion(+)
# Placeholder committed ✅
```

### Example 3: git-filter-repo Surgical Cleanup

**Repository state:**
- 23 commits total
- A leaked string appears in 10 files across history
- Need to remove it from ALL commits, keep history

**Execution:**
```bash
$ cat > replace.txt << EOF
<real-leaked-password>==>REDACTED_PASSWORD
<real-leaked-ip>==>REDACTED_IP
EOF

$ git filter-repo --force --replace-text replace.txt
```

**Result:**
- All commits preserved (dates, authors, messages intact)
- The leaked values are replaced by placeholders in every commit
- History rewritten, force push required

**Verification (pickaxe search of file contents across all history):**
```bash
$ git log --all -S"<real-leaked-password>" --oneline
# Empty: the string is no longer in any commit
```

## Integration

**When to Use Security Review:**

```yaml
# Use security review when:
use_cases:
  - Making repository public for first time
  - Migrating from private to public
  - Releasing a public project
  - Sharing code with contractors/clients
  - Creating documentation with examples
  - Any git push to public GitHub/GitLab

# Don't skip when:
never_skip:
  - "It's just documentation" (examples may contain real credentials)
  - "I already cleaned it" (git history persists)
  - "Nobody will notice" (search engines index everything)
  - "I'll clean it later" (later never comes)
```

**Configuration:**

```yaml
security_review_config:
  pre_commit_hook: .git/hooks/pre-commit (executable)
  gitignore_patterns: .gitignore (version controlled)
  manual_checklist: SECURITY_CHECKLIST.md (in repo)
  recovery_protocol: SECURITY_RULES.md (in repo)

  blocked_patterns:
    ip_address: '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b'
    password: "password[[:space:]]*(=|:)[[:space:]]*[\"'][^\"']{5,}[\"']"
    api_key: "(api_key|secret|token)[[:space:]]*(=|:)[[:space:]]*[\"'][^\"']{8,}[\"']"
    email: '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

  allowed_placeholders:
    passwords: [YOUR_PASSWORD, REDACTED_PASSWORD, ********]
    ips: [YOUR_SERVER_IP, 192.0.2.1, 0.0.0.0]
    emails: [your-email@example.com, user@example.com]
    domains: [your-app.your-domain.com, example.com]
```

**Success Criteria:**

```yaml
# Security review is successful when:
success_criteria:
  - Pre-commit hook blocks credential commits
  - .gitignore prevents staging sensitive files
  - Manual checklist finds zero sensitive data
  - All examples use placeholders
  - Recovery protocol tested and ready
  - Zero incidents in past 90 days

# Periodic validation (for example quarterly):
validation:
  - Scan all public repos for credentials
  - Verify pre-commit hooks installed
  - Test recovery protocol execution time
  - Update patterns based on new threats
```

## Version History

**v1.0.0** - Initial public release
- Security incident recovery and prevention pattern, based on credentials committed to a public repository
- 4-layer defense: pre-commit hooks, .gitignore, manual review, recovery protocol
- Recovery: git-filter-repo (surgical) or complete history reset (nuclear)
- Placeholder discipline (YOUR_PASSWORD, YOUR_SERVER_IP) is mandatory
- Behavioral change: zero tolerance for credential commits
- Status: ENFORCED
