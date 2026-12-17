---
name: autonomous-agent-circuit-breaker
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Autonomous Agent Circuit Breaker

**Transient failures in agent loops create infinite retry storms without detection + backoff**

## Problem

Autonomous agent systems without circuit breakers exhibit infinite retry storms:

**Problem 1: Silent Failures**
- Agents failing with cryptic messages: `Type: ClickUpTask_TODO | State: Failed | Working on: TASK_002`
- No visibility into WHY failures happen
- Console output lost in WinExe/service mode
- No file logging = invisible failures
- User has no idea system is broken

**Problem 2: Infinite Retry Storms**
- Transient failures (rate limits, network issues, temporary API errors)
- Agent fails → immediately retries → fails again → infinite loop
- No backoff, no cooldown, no circuit breaking
- Illustrative example: a very large number of agents spawned in one day, all hitting "You've hit your limit"
- Wasteful resource consumption
- No intelligent retry behavior

**Problem 3: Multi-Line CLI Args on Windows**
- ClickUp task descriptions contain markdown (newlines, bullets, code blocks)
- Passed as command-line arguments to `claude.cmd` (npm batch wrapper)
- Windows cmd.exe chokes on embedded newlines
- Args get mangled, prompts corrupted
- Agent receives malformed input → fails

**Inefficiency:**
- Many useless agent spawns (all failed the same way)
- Zero useful work accomplished
- Resource exhaustion
- No visibility into problem
- Manual intervention required

**Root Cause:** Autonomous agent systems lack failure detection, exponential backoff, and circuit breaking.

## Solution: Circuit Breaker + Exponential Backoff + File Logging

**Principle:** Detect failure patterns, back off exponentially, provide visibility and manual control

```yaml
circuit_breaker_architecture:
  detection:
    - Monitor agent exit codes (0 = success, non-zero = failure)
    - Count consecutive failures
    - Detect specific failure patterns (rate limits, API errors)
    - Track failure reasons (not just counts)

  exponential_backoff:
    - First failure: wait 5 minutes
    - Second failure: wait 10 minutes
    - Third failure: wait 20 minutes
    - Fourth+ failure: wait 30 minutes (cap)
    - Reset counter on first success

  file_logging:
    - Per-agent log files in publish/logs/
    - Console output invisible in WinExe mode
    - Timestamped entries with full context
    - Failure reasons logged

  dashboard_visibility:
    - Rich agent cards (status, duration, error messages)
    - Rate limit banner (when detected)
    - Active/Completed/Failed status badges
    - ClickUp task links (clickable)

  manual_control:
    - Pause button (stop spawning new agents)
    - Resume button (restart orchestration)
    - Model hot-swap (Opus/Sonnet/Haiku dropdown)
    - Graceful shutdown (wait for running agents)
```

## Implementation

### 1. Stdin Prompt Passing (Fix CLI Args)

**Problem:** Multi-line task descriptions passed as CLI args break on Windows

```csharp
// BEFORE (broken - CLI args)
var startInfo = new ProcessStartInfo
{
    FileName = "claude",
    Arguments = $"--prompt \"{taskDescription}\"",  // BREAKS on newlines
    UseShellExecute = false
};

// AFTER (fixed - stdin)
var startInfo = new ProcessStartInfo
{
    FileName = "claude",
    Arguments = "--print",  // No --prompt flag
    UseShellExecute = false,
    RedirectStandardInput = true,  // Enable stdin
    RedirectStandardOutput = true
};

var process = Process.Start(startInfo);

// Write prompt to stdin (handles newlines correctly)
using (var writer = process.StandardInput)
{
    writer.WriteLine(taskDescription);  // Multi-line OK
    writer.Close();
}
```

**Why stdin works:**
- Handles newlines, quotes, special chars correctly
- No Windows cmd.exe parsing involved
- Unlimited length (no arg length limits)
- Standard cross-platform pattern

### 2. Circuit Breaker with Exponential Backoff

**Detect failures and back off intelligently:**

```csharp
public class CircuitBreaker
{
    private int _consecutiveFailures = 0;
    private DateTime _nextRetryTime = DateTime.MinValue;
    private readonly int[] _backoffMinutes = { 5, 10, 20, 30 };  // Exponential with cap

    public bool CanRetry(AgentFailure failure)
    {
        // Check if in cooldown
        if (DateTime.UtcNow < _nextRetryTime)
        {
            LogInfo($"Circuit breaker active. Next retry at {_nextRetryTime}");
            return false;
        }

        // Detect specific failure patterns
        if (failure.Reason.Contains("You've hit your limit"))
        {
            // Rate limit detected - aggressive backoff
            var backoffIndex = Math.Min(_consecutiveFailures, _backoffMinutes.Length - 1);
            var backoffMinutes = _backoffMinutes[backoffIndex];
            _nextRetryTime = DateTime.UtcNow.AddMinutes(backoffMinutes);
            _consecutiveFailures++;

            LogWarning($"Rate limit detected. Backing off {backoffMinutes} minutes. Consecutive failures: {_consecutiveFailures}");
            BroadcastRateLimitBanner(backoffMinutes);
            return false;
        }

        // Other transient failures - standard backoff
        if (IsTransientFailure(failure))
        {
            var backoffIndex = Math.Min(_consecutiveFailures, _backoffMinutes.Length - 1);
            var backoffMinutes = _backoffMinutes[backoffIndex];
            _nextRetryTime = DateTime.UtcNow.AddMinutes(backoffMinutes);
            _consecutiveFailures++;
            return false;
        }

        // Not a transient failure - allow retry
        return true;
    }

    public void OnSuccess()
    {
        // Reset circuit breaker on first success
        _consecutiveFailures = 0;
        _nextRetryTime = DateTime.MinValue;
        LogInfo("Circuit breaker reset - agent succeeded");
    }

    private bool IsTransientFailure(AgentFailure failure)
    {
        return failure.Reason.Contains("timeout") ||
               failure.Reason.Contains("connection") ||
               failure.Reason.Contains("network") ||
               failure.ExitCode == -1;  // Process crash
    }
}
```

**Backoff progression:**
```
Failure 1: Wait 5 minutes  (give it time to recover)
Failure 2: Wait 10 minutes (problem persists, back off more)
Failure 3: Wait 20 minutes (serious issue, longer wait)
Failure 4+: Wait 30 minutes (capped - don't wait forever)
Success 1: Reset to 0 (problem resolved, resume normal operation)
```

### 3. File Logging (Mandatory for Background Services)

**Console output invisible in WinExe/service mode:**

```csharp
public class AgentFileLogger
{
    private readonly string _logDirectory;

    public AgentFileLogger(string logDirectory = "publish/logs")
    {
        _logDirectory = logDirectory;
        Directory.CreateDirectory(_logDirectory);
    }

    public async Task LogAgentExecution(string agentId, string taskId, Func<Task<ProcessResult>> agentWork)
    {
        var logPath = Path.Combine(_logDirectory, $"agent-{agentId}-{DateTime.UtcNow:yyyyMMdd-HHmmss}.log");

        using (var logFile = File.CreateText(logPath))
        {
            await logFile.WriteLineAsync($"[{DateTime.UtcNow:yyyy-MM-dd HH:mm:ss}] Agent {agentId} started");
            await logFile.WriteLineAsync($"Task ID: {taskId}");
            await logFile.WriteLineAsync("---");

            try
            {
                var result = await agentWork();

                await logFile.WriteLineAsync($"Exit Code: {result.ExitCode}");
                await logFile.WriteLineAsync($"Duration: {result.Duration}");
                await logFile.WriteLineAsync("STDOUT:");
                await logFile.WriteLineAsync(result.StandardOutput);

                if (!string.IsNullOrEmpty(result.StandardError))
                {
                    await logFile.WriteLineAsync("STDERR:");
                    await logFile.WriteLineAsync(result.StandardError);
                }

                if (result.ExitCode == 0)
                {
                    await logFile.WriteLineAsync("[SUCCESS] Agent completed successfully");
                }
                else
                {
                    await logFile.WriteLineAsync($"[FAILURE] Agent failed with exit code {result.ExitCode}");
                }
            }
            catch (Exception ex)
            {
                await logFile.WriteLineAsync($"[EXCEPTION] {ex.GetType().Name}: {ex.Message}");
                await logFile.WriteLineAsync(ex.StackTrace);
            }
        }
    }
}
```

**Why file logging is mandatory:**
- WinExe applications have no console window
- Windows Services have no interactive console
- IHostedService background tasks run headless
- SignalR broadcast is ephemeral (lost on refresh)
- File logs persist for debugging/auditing

### 4. Rich Dashboard Visibility

**Users need to SEE what's happening:**

```html
<!-- Agent Status Card -->
<div class="agent-card status-{status}">
  <div class="agent-header">
    <a href="{clickUpUrl}" target="_blank" class="task-link">
      {taskTitle}
    </a>
    <span class="badge badge-{status}">{status}</span>
  </div>
  <div class="agent-meta">
    <span>Started: {startTime}</span>
    <span>Duration: {duration}</span>
  </div>
  {#if errorMessage}
  <div class="agent-error">
    {errorMessage}
  </div>
  {/if}
</div>

<!-- Rate Limit Banner (conditional) -->
{#if rateLimitActive}
<div class="banner banner-warning">
  ⚠️ Rate limit detected. Backing off for {backoffMinutes} minutes. Next retry at {nextRetryTime}.
</div>
{/if}

<!-- Control Bar -->
<div class="control-bar">
  <select id="modelSelect">
    <option value="opus">Claude Opus (most capable)</option>
    <option value="sonnet" selected>Claude Sonnet (balanced)</option>
    <option value="haiku">Claude Haiku (fastest)</option>
  </select>

  <button id="pauseBtn">⏸️ Pause</button>
  <button id="resumeBtn">▶️ Resume</button>
  <button id="shutdownBtn">🛑 Shutdown</button>
</div>
```

**Dashboard features:**
- **Real-time updates** via SignalR (5s broadcast interval)
- **Clickable ClickUp links** for task context
- **Status badges** (Active/Completed/Failed with color coding)
- **Error messages** inline (no need to check logs)
- **Rate limit banner** (warns about backoff state)
- **Model hot-swap** (change model without restart)
- **Manual controls** (pause/resume/shutdown)

### 5. Graceful Shutdown Protocol

**Don't kill running agents mid-work:**

```csharp
public class OrchestrationService : BackgroundService
{
    private volatile bool _isPaused = false;
    private volatile bool _isShuttingDown = false;
    private readonly AgentCoordinator _coordinator;
    private readonly IHostApplicationLifetime _lifetime;

    public async Task ShutdownGracefully()
    {
        _isShuttingDown = true;  // Stop spawning new agents

        // Wait for all running agents to complete
        await _coordinator.WaitForAllAgentsAsync();

        // Signal application shutdown
        _lifetime.StopApplication();
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested && !_isShuttingDown)
        {
            if (_isPaused)
            {
                await Task.Delay(1000, stoppingToken);
                continue;
            }

            // Check circuit breaker before spawning
            if (!_coordinator.CanSpawnAgent())
            {
                await Task.Delay(60000, stoppingToken);  // Wait 1 minute, check again
                continue;
            }

            // Spawn agent
            await _coordinator.SpawnNextAgent();
        }
    }
}

public class AgentCoordinator
{
    private readonly SemaphoreSlim _semaphore = new SemaphoreSlim(3, 3);  // Max 3 concurrent
    private readonly List<Task> _runningAgents = new List<Task>();

    public async Task WaitForAllAgentsAsync()
    {
        if (_runningAgents.Any())
        {
            await Task.WhenAll(_runningAgents);
        }
    }
}
```

**Shutdown sequence:**
1. Set `_isShuttingDown = true` (stop main loop)
2. Wait for all running agents to finish naturally
3. Call `IHostApplicationLifetime.StopApplication()` (clean shutdown)
4. No agents killed mid-task
5. No incomplete work left

## Behavioral Tests

**Test 1: Exponential Backoff on Rate Limit**
```yaml
scenario: Agent hits rate limit 3 times in a row
expected_behavior: |
  Circuit breaker activates with exponential backoff:
  - Failure 1: Wait 5 minutes
  - Failure 2: Wait 10 minutes
  - Failure 3: Wait 20 minutes
  - Dashboard shows rate limit banner with countdown
  - No new agents spawned during backoff
verification: |
  # Simulate 3 consecutive rate limit failures
  for i in range(3):
      result = coordinator.spawn_agent(task)
      assert result.exit_code != 0
      assert "You've hit your limit" in result.error

  # Verify backoff applied
  assert circuit_breaker.next_retry_time > datetime.utcnow()
  assert circuit_breaker.consecutive_failures == 3

  # Verify no agents spawned during backoff
  assert coordinator.can_spawn_agent() == False
failure_mode: No backoff, a flood of agents spawned hitting the same rate limit
```

**Test 2: Stdin Handles Multi-Line Prompts**
```yaml
scenario: ClickUp task description contains markdown with newlines
expected_behavior: |
  - Multi-line description passed via stdin (not CLI args)
  - Agent receives complete prompt correctly
  - No mangled newlines or truncation
  - Agent executes successfully
verification: |
  task_description = """
  # Task Title

  ## Description
  - Bullet 1
  - Bullet 2

  ```python
  code block with newlines
  ```
  """

  result = coordinator.spawn_agent_stdin(task_description)
  assert result.exit_code == 0
  assert "complete prompt correctly" in result.stdout
failure_mode: CLI args mangle newlines, agent receives corrupted prompt
```

**Test 3: File Logging Captures Failures**
```yaml
scenario: Agent fails with exception
expected_behavior: |
  - Exception logged to file (publish/logs/agent-XXX.log)
  - Log includes timestamp, task ID, exit code, stdout, stderr, exception
  - Log persists after WinExe closes
  - User can debug from log file
verification: |
  # Trigger agent failure
  result = coordinator.spawn_agent(failing_task)
  assert result.exit_code != 0

  # Verify log file exists
  log_files = glob.glob("publish/logs/agent-*.log")
  assert len(log_files) > 0

  # Verify log content
  log_content = read_file(log_files[0])
  assert "EXCEPTION" in log_content
  assert "StackTrace" in log_content
failure_mode: Console output lost, no file logs, zero debugging info
```

**Test 4: Graceful Shutdown Waits for Agents**
```yaml
scenario: User clicks shutdown while 2 agents are running
expected_behavior: |
  - Orchestration stops spawning new agents
  - Waits for 2 running agents to complete
  - Then calls IHostApplicationLifetime.StopApplication()
  - No agents killed mid-task
verification: |
  # Start 2 long-running agents
  agent1 = coordinator.spawn_agent(task1)  # 30s duration
  agent2 = coordinator.spawn_agent(task2)  # 30s duration

  # Trigger shutdown
  await orchestration.shutdown_gracefully()

  # Verify agents completed before shutdown
  assert agent1.completed == True
  assert agent2.completed == True
  assert orchestration.is_shutdown == True
failure_mode: Agents killed mid-task, incomplete work, corrupted state
```

## Examples

### Example 1: Rate-limit flood

**Before circuit breaker:**
```
Agent 1: Failed (rate limit) → retry immediately
Agent 2: Failed (rate limit) → retry immediately
Agent 3: Failed (rate limit) → retry immediately
...
Agent 2502: Failed (rate limit) → retry immediately

Result: a flood of agents spawned, none successful, all resources wasted
```

**After circuit breaker:**
```
Agent 1: Failed (rate limit) → backoff 5 minutes
[5 min wait]
Agent 2: Failed (rate limit) → backoff 10 minutes
[10 min wait]
Agent 3: Failed (rate limit) → backoff 20 minutes
[20 min wait]
Agent 4: Success → reset backoff to 0
Agent 5: Success → continue normal operation

Result: 5 agents spawned, far less waste
```

### Example 2: Multi-Line Prompt via Stdin

**CLI args (broken):**
```bash
claude --prompt "Task: Fix bug

Steps:
- Read file
- Apply fix"
# Windows cmd.exe mangles this into:
# claude --prompt "Task: Fix bug
# Steps:
# - Read file
# Agent receives corrupted prompt
```

**Stdin (works):**
```csharp
var startInfo = new ProcessStartInfo
{
    FileName = "claude",
    Arguments = "--print",
    RedirectStandardInput = true
};

var process = Process.Start(startInfo);
process.StandardInput.WriteLine("Task: Fix bug\n\nSteps:\n- Read file\n- Apply fix");
process.StandardInput.Close();

// Agent receives complete, unmangled prompt
```

### Example 3: Dashboard Visibility

**User sees:**
```
[Active Agent Cards]
┌─────────────────────────────────────────────────┐
│ Fix login bug (ClickUp #TASK_002)       [Active]│
│ Started: 10:34:22 | Duration: 1m 23s            │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ Add payment integration (ClickUp #TASK_003)    │
│                                      [Completed] │
│ Started: 10:32:15 | Duration: 2m 07s            │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ Refactor API endpoints (ClickUp #TASK_004)     │
│                                         [Failed] │
│ Started: 10:30:01 | Duration: 0m 15s            │
│ Error: You've hit your limit. Please try again. │
└─────────────────────────────────────────────────┘

[Rate Limit Banner]
⚠️ Rate limit detected. Backing off for 10 minutes. Next retry at 10:45.

[Control Bar]
Model: [Sonnet ▼] | [⏸️ Pause] [▶️ Resume] [🛑 Shutdown]
```

## Integration

**When to Use Circuit Breaker:**

```yaml
# Use circuit breaker when:
use_cases:
  - Autonomous agent loops with potential transient failures
  - Background services spawning external processes
  - Systems with rate-limited APIs
  - Orchestration systems managing concurrent work
  - Any system where failures should trigger backoff

# Don't use when:
avoid_cases:
  - Single-shot operations (no retry loop)
  - Manual/interactive systems (user handles failures)
  - Non-transient failures (permanent errors, not worth retrying)
  - Failures that need immediate user intervention
```

**Configuration:**

```yaml
circuit_breaker_config:
  backoff_minutes: [5, 10, 20, 30]  # Exponential with cap
  max_concurrent_agents: 3
  log_directory: "publish/logs"
  dashboard_broadcast_interval_seconds: 5

  transient_failure_indicators:
    - "timeout"
    - "connection"
    - "network"
    - "rate limit"
    - "temporarily unavailable"

  permanent_failure_indicators:
    - "authentication failed"
    - "not found"
    - "forbidden"
    - "invalid syntax"
```

**Success Criteria:**

```yaml
# Circuit breaker is successful when:
success_criteria:
  - Consecutive failures trigger exponential backoff
  - Rate limits detected and handled gracefully
  - File logs persist for all agent executions
  - Dashboard shows real-time agent status
  - Manual controls (pause/resume/shutdown) work correctly
  - Multi-line prompts passed correctly via stdin
  - Graceful shutdown waits for running agents
  - First success resets backoff counter
```

## Version History

**v1.0.0** - Initial public release
- Autonomous agent circuit breaker pattern
- Example: a flood of failed agents reduced to a handful (illustrative)
- Three root causes fixed: CLI args (stdin), no backoff (circuit breaker), no logs (file logging)
- Four features added: hot-swap model, graceful shutdown, pause/resume, rich dashboard
- Key innovation: Exponential backoff (5→10→20→30min cap) prevents retry storms
- Behavioral change: transient failures trigger intelligent backoff instead of infinite retry
- Status: pattern
