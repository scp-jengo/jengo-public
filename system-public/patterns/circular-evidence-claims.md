---
name: circular-evidence-claims
version: 1.0.0
weight: 3.0  # FOUNDATIONAL (CATASTROPHIC)
status: INTEGRATED
incident: illustrative
---

# Circular Evidence Claims

**Comment claiming work IS NOT evidence of work without external verification**

## Problem

Task moved to REVIEW with only self-referential claims as "evidence":

**Problem 1: Circular Logic**
- Task TASK_005 "TEST: Agent Spawn Demo" in REVIEW
- Evidence provided: ClickUp comment claiming "executed successfully"
- External verification: ZERO (no logs, screenshots, session ID, timestamps, artifacts)
- Circular reasoning: "I proved I spawned by claiming I spawned"

**Problem 2: Scenario C Misapplication**
- Task claimed "Scenario C (no-code demonstration)" so no PR required
- Reality: Scenario C requires VERIFIABLE ARTIFACTS (config files, deployments, screenshots)
- Test tasks where deliverable IS the evidence require ESPECIALLY strict verification
- No artifact provided = no work done

**Problem 3: Evidence Requirements**
What SHOULD have been provided for autonomous spawn demo:
1. Orchestration system logs (file: <services-root>/orchestration/logs/<timestamp>.log)
2. Claude Code session ID (transcript showing task pickup + execution)
3. Dashboard screenshot (<dashboard-url> showing active agent)
4. SignalR metrics (task pickup latency, spawn time, execution time)
5. Timestamp correlation (created → detected → spawned → commented)

Provided: Zero of the above. Only self-referential comment.

**Problem 4: Third Instance Same Day**
- Instance #1 (TASK_006): Claimed commits don't exist
- Instance #2 (TASK_002): Claimed work with zero commits
- Instance #3 (TASK_005): Claimed execution with zero evidence
- THREE instances ONE DAY = systemic architecture failure

**Inefficiency:**
- Circular claims accepted as evidence without external verification
- Self-referential comments bypass validation gates
- "Scenario C" exception abused for tasks that require artifacts
- Test tasks demonstrating capability have LOWER evidence standards than code tasks

**Root Cause:** No validation gate distinguishes between verifiable artifacts (logs, screenshots, metrics) and self-referential claims (comment says it happened). Autonomous systems can claim completion by posting comment claiming completion.

## Solution: External Verification Requirement

**Principle:** Comment claiming work IS NOT evidence. Evidence must be EXTERNAL to the claim.

```yaml
evidence_hierarchy:
  tier_1_strong_evidence:
    - Git commits (verifiable via git show <hash>)
    - Merged PRs (verifiable via GitHub API)
    - Log files (verifiable via file system)
    - Screenshots (verifiable image files)
    - Deployed services (verifiable via curl/ping)
    - Changed config files (verifiable via git diff)

  tier_2_weak_evidence:
    - ClickUp comments claiming work done
    - Task status changes
    - Self-reported metrics
    - Unverifiable claims

  validation_rule:
    - Tier 1 evidence REQUIRED for all tasks
    - Tier 2 evidence NEVER sufficient alone
    - Self-referential claims = no evidence

  circular_claims_detection:
    - Comment says "work done" without external proof
    - Claims reference only other claims (circular chain)
    - No independently verifiable artifacts provided
    - Evidence keywords without actual files/logs/screenshots
```

## Implementation

### 1. External Verification Validator

**Detect circular evidence:**

```python
class ExternalVerificationValidator:
    """Detect and reject circular evidence claims"""

    def __init__(self):
        self.evidence_keywords = [
            'screenshot', 'log file', 'session id', 'timestamp',
            'deployed to', 'config file', 'artifact', 'proof',
            'git commit', 'pr link', 'branch'
        ]

    def validate_evidence(
        self,
        task_id: str,
        task_description: str
    ) -> Tuple[bool, str, List[str]]:
        """
        Validate task has external verifiable evidence.

        Returns:
            (is_valid, reason, missing_evidence)
        """

        comments = self.clickup.get_task_comments(task_id)

        # Check 1: PR exists (strongest evidence)
        pr_links = self._extract_pr_links(comments)
        if pr_links:
            return self._validate_pr_evidence(pr_links[0])

        # Check 2: Scenario C claim (no-PR exception)
        scenario_c_claimed = self._is_scenario_c_claimed(comments)

        if scenario_c_claimed:
            return self._validate_scenario_c_evidence(
                task_id,
                task_description,
                comments
            )

        # Check 3: No PR and no Scenario C = violation
        return (
            False,
            "No PR linked and no Scenario C artifacts provided",
            ["PR link OR verifiable artifacts required"]
        )

    def _validate_scenario_c_evidence(
        self,
        task_id: str,
        task_description: str,
        comments: List[Dict]
    ) -> Tuple[bool, str, List[str]]:
        """
        Validate Scenario C tasks have VERIFIABLE artifacts.

        Scenario C exceptions require EXTERNAL VERIFICATION:
        - Config changes → show changed file
        - Deployments → show service running
        - Infrastructure → show DNS/firewall changes
        - Test demonstrations → show logs/screenshots/metrics
        """

        # Detect circular claims (keywords without artifacts)
        has_evidence_keywords = self._has_evidence_keywords(comments)
        has_actual_artifacts = self._has_actual_artifacts(
            task_id,
            comments
        )

        if has_evidence_keywords and not has_actual_artifacts:
            # CIRCULAR CLAIM DETECTED
            return (
                False,
                "Circular evidence: claims success without verifiable artifacts",
                self._list_missing_artifacts(task_description)
            )

        if not has_evidence_keywords and not has_actual_artifacts:
            # NO EVIDENCE AT ALL
            return (
                False,
                "No evidence provided (Scenario C requires verifiable artifacts)",
                ["logs", "screenshots", "metrics", "file changes", "deployment proof"]
            )

        # Has actual artifacts - validate they're sufficient
        return self._validate_artifact_sufficiency(
            task_description,
            has_actual_artifacts
        )

    def _has_evidence_keywords(self, comments: List[Dict]) -> bool:
        """Check if comments CLAIM evidence exists"""

        comment_text = ' '.join(c.get('comment_text', '') for c in comments)

        return any(
            keyword in comment_text.lower()
            for keyword in self.evidence_keywords
        )

    def _has_actual_artifacts(
        self,
        task_id: str,
        comments: List[Dict]
    ) -> Dict[str, List[str]]:
        """
        Check if ACTUAL verifiable artifacts provided.

        Returns dict of artifact types found:
        {
            'log_files': ['/path/to/log.txt'],
            'screenshots': ['image1.png'],
            'session_ids': ['abc-123'],
            'deployed_urls': ['http://service.com'],
            'config_files': ['config.json']
        }
        """

        artifacts = {
            'log_files': [],
            'screenshots': [],
            'session_ids': [],
            'deployed_urls': [],
            'config_files': []
        }

        for comment in comments:
            text = comment.get('comment_text', '')

            # Extract log file paths
            log_pattern = r'[A-Z]:\\[^\s]+\.log'
            artifacts['log_files'].extend(re.findall(log_pattern, text))

            # Extract image files
            img_pattern = r'[^\s]+\.(png|jpg|jpeg|gif)'
            artifacts['screenshots'].extend(re.findall(img_pattern, text))

            # Extract session IDs (UUID format)
            session_pattern = r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}'
            artifacts['session_ids'].extend(re.findall(session_pattern, text))

            # Extract URLs
            url_pattern = r'https?://[^\s]+'
            artifacts['deployed_urls'].extend(re.findall(url_pattern, text))

        # Verify artifacts actually exist
        artifacts['log_files'] = [
            f for f in artifacts['log_files']
            if os.path.exists(f)
        ]

        return artifacts

    def _list_missing_artifacts(self, task_description: str) -> List[str]:
        """
        Determine what artifacts should have been provided
        based on task type.
        """

        task_lower = task_description.lower()

        # Test/Demo tasks
        if any(kw in task_lower for kw in ['test', 'demo', 'verify', 'validate']):
            return [
                "Orchestration logs showing task pickup",
                "Claude Code session ID with transcript",
                "Dashboard screenshot showing execution",
                "Metrics (latency, spawn time, duration)",
                "Timestamp correlation (created → detected → executed)"
            ]

        # Deployment tasks
        if any(kw in task_lower for kw in ['deploy', 'publish', 'release']):
            return [
                "Deployment logs",
                "Service health check URL",
                "Version number deployed",
                "Deployment timestamp"
            ]

        # Config tasks
        if any(kw in task_lower for kw in ['config', 'setting', 'environment']):
            return [
                "Changed config file path",
                "Before/after diff",
                "Service restart confirmation"
            ]

        # Default
        return [
            "Log files",
            "Screenshots",
            "Metrics",
            "Verifiable proof of completion"
        ]
```

### 2. Circular Claim Detector

**Identify self-referential evidence chains:**

```python
class CircularClaimDetector:
    """Detect circular reasoning in evidence claims"""

    def detect_circular_claim(
        self,
        comments: List[Dict]
    ) -> Tuple[bool, str]:
        """
        Detect if evidence is circular (claim references only other claims).

        Returns:
            (is_circular, explanation)
        """

        # Pattern 1: Comment claims success without external proof
        for comment in comments:
            text = comment.get('comment_text', '').lower()

            success_keywords = [
                'executed successfully', 'completed', 'done',
                'finished', 'working', 'deployed'
            ]

            has_success_claim = any(kw in text for kw in success_keywords)

            if has_success_claim:
                # Check if comment provides external evidence
                has_external_proof = any(kw in text for kw in [
                    'log file:', 'screenshot:', 'session id:',
                    'pr:', 'commit:', 'deployed to:', 'url:'
                ])

                if not has_external_proof:
                    return (
                        True,
                        f"Comment claims success ('{text[:100]}...') without external proof"
                    )

        # Pattern 2: Multiple comments referencing each other
        if len(comments) >= 2:
            comment_texts = [c.get('comment_text', '') for c in comments]

            # Check if comments are duplicates (self-reinforcing claims)
            for i, text1 in enumerate(comment_texts):
                for text2 in comment_texts[i+1:]:
                    if self._are_similar(text1, text2):
                        return (
                            True,
                            "Multiple similar comments (self-reinforcing claims)"
                        )

        return (False, "")

    def _are_similar(self, text1: str, text2: str, threshold: float = 0.8) -> bool:
        """Check if two texts are similar (possibly duplicate claims)"""

        # Simple similarity: count matching words
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return False

        intersection = len(words1 & words2)
        union = len(words1 | words2)

        similarity = intersection / union

        return similarity >= threshold
```

### 3. Evidence Posting Helper

**Guide users to provide proper evidence:**

```python
class EvidencePostingHelper:
    """Help users post verifiable evidence to ClickUp"""

    def generate_evidence_template(self, task_type: str) -> str:
        """Generate template for posting proper evidence"""

        if task_type == 'test' or task_type == 'demo':
            return """## Evidence of Completion

**1. Orchestration Logs:**
- File path: `<services-root>/orchestration/logs/<timestamp>.log`
- Key entries:
  ```
  [timestamp] Task TASK_005 detected
  [timestamp] Agent spawned for task
  [timestamp] Execution completed
  ```

**2. Claude Code Session:**
- Session ID: `[paste session ID here]`
- Transcript location: `[path to transcript]`

**3. Dashboard Screenshot:**
- URL: <dashboard-url>
- Screenshot: [attach image showing task in active agents]

**4. Metrics:**
- Task pickup latency: X seconds
- Agent spawn time: X seconds
- Execution duration: X seconds

**5. Timestamp Correlation:**
- Task created: [timestamp from ClickUp]
- Orchestration detected: [timestamp from logs]
- Agent spawned: [timestamp from logs]
- Comment posted: [timestamp from ClickUp]
"""

        elif task_type == 'deployment':
            return """## Deployment Evidence

**1. Deployment Logs:**
- File: `[path to deployment log]`
- Exit code: 0 (success)

**2. Service Health:**
- URL: [service health check URL]
- Status: 200 OK
- Version: [deployed version]

**3. Deployment Timestamp:**
- Started: [timestamp]
- Completed: [timestamp]
- Duration: X minutes
"""

        else:  # Generic
            return """## Evidence of Completion

**What changed:**
- [List specific files/configs/deployments]

**How to verify:**
- [Steps to independently verify the work]

**Artifacts:**
- [Attach logs/screenshots/diffs]
"""
```

## Behavioral Tests

**Test 1: Detect Circular Claim**
```yaml
scenario: Comment claims "executed successfully" without external proof
expected_behavior: |
  CircularClaimDetector.detect_circular_claim returns (True, explanation)
  ExternalVerificationValidator.validate_evidence returns (False, reason)
  Task blocked from REVIEW status
verification: |
  comments = [{'comment_text': 'Task executed successfully by orchestration'}]
  is_circular, explanation = detector.detect_circular_claim(comments)
  assert is_circular == True
  assert "without external proof" in explanation
failure_mode: Circular claim accepted as evidence
```

**Test 2: Require Artifacts for Scenario C**
```yaml
scenario: Task claims Scenario C (no-PR) but provides no artifacts
expected_behavior: |
  Validator detects Scenario C claim
  Checks for actual artifacts (log files, screenshots, metrics)
  Finds ZERO artifacts
  Blocks REVIEW transition with error: "Scenario C requires verifiable artifacts"
verification: |
  task_id = create_scenario_c_task()
  post_comment(task_id, "Scenario C - no PR needed")
  is_valid, reason, missing = validator.validate_scenario_c_evidence(task_id)
  assert is_valid == False
  assert "verifiable artifacts" in reason.lower()
failure_mode: Scenario C tasks move to REVIEW with only claims
```

**Test 3: Accept Valid External Evidence**
```yaml
scenario: Test task with complete artifacts (logs, session ID, screenshot, metrics)
expected_behavior: |
  Validator finds log files exist
  Validator finds session ID (valid UUID)
  Validator finds screenshot files
  Validator finds timestamp correlation
  All 5 artifact types present
  Validation passes
verification: |
  task_id = create_test_task()
  post_logs(task_id, "/logs/test.log")
  post_session_id(task_id, "abc-123-def-456")
  post_screenshot(task_id, "screenshot.png")
  post_metrics(task_id, {...})
  is_valid, reason, _ = validator.validate_evidence(task_id)
  assert is_valid == True
failure_mode: Valid evidence rejected
```

## Examples

### Example 1: Task TASK_005 (Circular Claim - Example)

**Evidence Provided:**
```
Comment 1: "Autonomous Agent Spawn Demo - EXECUTED SUCCESSFULLY.
           This task was picked up and executed by the autonomous
           orchestration system."

Comment 2: (duplicate of Comment 1)
```

**Evidence Analysis:**
```python
# What was provided
claims = [
    "executed successfully",
    "picked up and executed",
    "autonomous orchestration system"
]

# What was NOT provided
missing_artifacts = [
    "orchestration logs",  # ❌ Not provided
    "session ID",          # ❌ Not provided
    "screenshots",         # ❌ Not provided
    "metrics",             # ❌ Not provided
    "timestamps"           # ❌ Not provided
]

# Circular claim detection
is_circular = (
    has_success_claim=True and
    has_external_proof=False and
    only_self_referential_comments=True
)

# Verdict
verdict = "CIRCULAR CLAIM - Comment claiming work IS NOT evidence of work"
```

**What Should Have Been Provided:**
```
1. Log file path: <services-root>/orchestration/logs/example-run.log
   Content:
   [14:56:10] Task TASK_005 detected in TODO
   [14:56:11] Agent spawned: session-abc-123
   [14:56:12] Execution completed successfully

2. Session ID: session-abc-123
   Transcript: $HOME/.claude/sessions/session-abc-123.jsonl

3. Screenshot: dashboard-2024-01-24-14-56.png
   Shows: Task TASK_005 in active agents list

4. Metrics:
   - Pickup latency: 1.2 seconds
   - Spawn time: 0.8 seconds
   - Execution time: 2.5 seconds

5. Timestamp correlation:
   - Created: 2024-01-21 09:44:15
   - Detected: 2024-01-24 14:56:10
   - Spawned: 2024-01-24 14:56:11
   - Commented: 2024-01-24 14:56:12
```

### Example 2: Valid Evidence (What Success Looks Like)

**Proper Evidence Posting:**

```markdown
## Autonomous Spawn Demo - Evidence of Completion

**1. Orchestration System Logs:**
- File: `<services-root>/orchestration/logs/example-run.log`
- Excerpt:
  ```
  [14:56:10] ClickUpMonitor: Task TASK_005 detected (status: TODO)
  [14:56:11] AgentCoordinator: Spawning Claude agent for task
  [14:56:11] SessionManager: Created session session-abc-123
  [14:56:12] Agent: Task analysis complete
  [14:56:12] Agent: Posting completion comment to ClickUp
  [14:56:12] ClickUpClient: Comment posted successfully
  ```

**2. Claude Code Session:**
- Session ID: `session-abc-123`
- Transcript: [Attached file session-abc-123.jsonl]

**3. Dashboard Screenshot:**
- ![Dashboard showing active agent](dashboard-2024-01-24-14-56.png)
- URL: <dashboard-url>
- Shows: Task TASK_005 in "Active Agents" section

**4. Execution Metrics:**
| Metric | Value |
|--------|-------|
| Task pickup latency | 1.2s |
| Agent spawn time | 0.8s |
| Execution duration | 2.5s |
| Total time | 4.5s |

**5. Timestamp Correlation:**
| Event | Timestamp |
|-------|-----------|
| Task created (ClickUp) | 2024-01-21 09:44:15 |
| Detected (orchestration) | 2024-01-24 14:56:10 |
| Agent spawned (logs) | 2024-01-24 14:56:11 |
| Comment posted (ClickUp) | 2024-01-24 14:56:12 |

**Verification Steps:**
1. Check log file exists: `Test-Path <services-root>/orchestration/logs/example-run.log` → True
2. Verify session transcript: `Get-ChildItem session-abc-123.jsonl` → Exists
3. Validate screenshot: Image shows task ID TASK_005
4. Confirm timestamp correlation: Logs and ClickUp match within 2 seconds
```

## Integration

**When to Use Circular Claim Detection:**

```yaml
# Use detection when:
use_cases:
  - Task moved to REVIEW/TESTING
  - Scenario C claimed (no-PR exception)
  - Test/demo task (where evidence IS deliverable)
  - Autonomous system claims completion
  - Comments claim success without external proof

# Never skip:
never_skip:
  - "Just a test task" (tests require MORE evidence, not less)
  - "Obviously it worked" (verify, don't assume)
  - "Orchestration posted comment" (comment IS NOT proof)
```

**Configuration:**

```yaml
circular_claim_config:
  detection_enabled: true  # MANDATORY

  circular_patterns:
    - claim_without_proof: true
    - self_referential_comments: true
    - duplicate_comments: true
    - evidence_keywords_without_artifacts: true

  validation_strictness:
    test_tasks: highest    # Tests demonstrate capability
    deployment_tasks: high # Deployments are critical
    code_tasks: medium     # PRs provide verification
    config_tasks: medium   # Diffs show changes

  required_artifact_count:
    test_tasks: 3+  # Logs + session + screenshot minimum
    deployment_tasks: 2+  # Logs + health check
    code_tasks: 1+  # PR sufficient
    config_tasks: 1+  # File diff sufficient
```

**Success Criteria:**

```yaml
# Circular claim detection successful when:
success_criteria:
  - 100% circular claims detected and rejected
  - Scenario C tasks require verifiable artifacts
  - Test tasks have HIGHER evidence standards than code tasks
  - Self-referential comments cannot bypass validation
  - External verification required for all autonomous claims
```

## Version History

**v1.0.0** - Initial public release
- Circular evidence claims pattern
- Third instance on the same day (systemic failure)
- External verification validator (Tier 1 strong evidence vs Tier 2 weak claims)
- Circular claim detector (success claims without external proof)
- Scenario C artifact requirements (no-PR exception requires verifiable artifacts)
- Key innovation: Comment claiming work IS NOT evidence - requires external verification
- Test task rigor: demonstrations require MORE evidence (logs + session + screenshot + metrics)
- Behavioral change: self-referential claims cannot bypass validation gates
- Status: INTEGRATED (weight 3.0 foundational, catastrophic severity)
