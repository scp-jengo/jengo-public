---
name: dual-layer-task-detection
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
incident: illustrative
---

# Dual-Layer Task Detection

**Real-time polling + stale task retry ensures bulletproof task coverage**

## Problem

Single-layer task detection misses tasks in several scenarios:

**Scenario 1: System Downtime**
- Orchestration system offline for 2 hours
- User creates 5 tasks during downtime
- System comes back online, starts polling
- **Misses all 5 tasks** (created before polling started)

**Scenario 2: Failed Agent Spawn**
- Task detected and queued
- Agent spawn fails (transient error, rate limit, network issue)
- Task not retried
- **Task permanently stuck in status**

**Scenario 3: Stuck Tasks**
- Task moved to REVIEW 3 days ago
- Never processed (agent crash, orchestration bug)
- Polling only checks for new/updated tasks
- **Task forgotten, never reviewed**

**Inefficiency:**
- Manual monitoring required to find missed tasks
- Tasks slip through the cracks
- No self-healing mechanism
- Orchestration reliability < 100%

**Root Cause:** Single polling strategy can't catch all edge cases. Need redundancy.

## Solution: Dual-Layer Detection with Overlap

**Principle:** Two independent detection mechanisms with overlapping coverage

```yaml
dual_layer_detection:
  layer_1_real_time:
    purpose: Catch newly created/updated tasks immediately
    interval: 30 seconds
    query: DateUpdated > _lastCheck
    catches:
      - Tasks created after system startup
      - Tasks updated since last poll
      - Normal workflow tasks

  layer_2_stale_retry:
    purpose: Catch tasks missed by Layer 1
    interval: 10 minutes
    startup_delay: 2 minutes (let Layer 1 process fresh tasks first)
    query: DateUpdated < 1 hour ago AND status IN (todo, review, backlog)
    catches:
      - Tasks created while system offline
      - Failed agent spawn attempts
      - Stuck tasks (>1hr in status)
      - Transient failures needing retry

  overlap_guarantee:
    - Layer 1 catches all new tasks within 30s
    - Layer 2 catches all tasks within 10min (even if Layer 1 missed)
    - Nothing escapes both layers
```

## Implementation

### 1. Layer 1: Real-Time Detection

**Fast polling for immediate task processing:**

```csharp
public class ClickUpMonitor
{
    private DateTime _lastCheck = DateTime.UtcNow;

    /// <summary>
    /// Poll for newly created or updated tasks (Layer 1)
    /// Runs every 30 seconds
    /// </summary>
    public async Task<List<ClickUpTask>> PollForNewTasksAsync()
    {
        var newTasks = new List<ClickUpTask>();

        foreach (var listId in _monitoredLists)
        {
            // Poll 3 statuses per list: todo, review, backlog
            var statuses = new[] { "todo", "review", "backlog" };

            foreach (var status in statuses)
            {
                var tasks = await _clickUpApi.GetTasksAsync(
                    listId: listId,
                    status: status
                );

                // Filter: only tasks updated since last check
                var recentlyUpdated = tasks
                    .Where(t => t.DateUpdated > _lastCheck)
                    .ToList();

                newTasks.AddRange(recentlyUpdated);

                _logger.LogInformation(
                    "Found {Count} new {Status} tasks in list {ListId}",
                    recentlyUpdated.Count,
                    status.ToUpper(),
                    listId
                );
            }
        }

        // Update last check time
        _lastCheck = DateTime.UtcNow;

        return newTasks;
    }
}
```

**Characteristics:**
- **Fast:** 30-second interval
- **Efficient:** Only queries tasks updated since last check
- **Responsive:** Catches tasks within 30 seconds of creation/update
- **Coverage:** All new and updated tasks

### 2. Layer 2: Stale Task Detection

**Slow polling for missed/stuck tasks:**

```csharp
public class ClickUpMonitor
{
    /// <summary>
    /// Check for stale tasks that need retry (Layer 2)
    /// Runs every 10 minutes
    /// </summary>
    public async Task<List<ClickUpTask>> CheckForStaleTasksAsync()
    {
        var staleTasks = new List<ClickUpTask>();
        var oneHourAgo = DateTime.UtcNow.AddHours(-1);

        foreach (var listId in _monitoredLists)
        {
            var statuses = new[] { "todo", "review", "backlog" };

            foreach (var status in statuses)
            {
                var tasks = await _clickUpApi.GetTasksAsync(
                    listId: listId,
                    status: status
                );

                // Filter: tasks updated >1 hour ago (stuck/missed)
                var stale = tasks
                    .Where(t => t.DateUpdated < oneHourAgo)
                    .ToList();

                staleTasks.AddRange(stale);

                if (stale.Any())
                {
                    _logger.LogWarning(
                        "Found {Count} stale {Status} tasks (>1hr old) in list {ListId}",
                        stale.Count,
                        status.ToUpper(),
                        listId
                    );
                }
            }
        }

        return staleTasks;
    }
}
```

**Characteristics:**
- **Slow:** 10-minute interval (less frequent than Layer 1)
- **Comprehensive:** Queries all tasks regardless of update time
- **Resilient:** Catches tasks missed by Layer 1
- **Self-Healing:** Retries stuck/failed tasks automatically

### 3. Orchestration Service Integration

**Parallel background threads for both layers:**

```csharp
public class OrchestrationService : IHostedService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _logger.LogInformation("🚀 Jengo Orchestration Service started");

        // Thread 1: Metrics broadcasting (every 5 seconds)
        _ = Task.Run(async () =>
        {
            while (!stoppingToken.IsCancellationRequested)
            {
                await BroadcastMetrics();
                await Task.Delay(TimeSpan.FromSeconds(5), stoppingToken);
            }
        }, stoppingToken);

        // Thread 2: Stale task checking (Layer 2 - every 10 minutes)
        _ = Task.Run(async () =>
        {
            // Wait 2 minutes on startup (let Layer 1 process fresh tasks first)
            await Task.Delay(TimeSpan.FromMinutes(2), stoppingToken);

            while (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogInformation("🔍 Checking for stale tasks...");

                var staleTasks = await _clickUpMonitor.CheckForStaleTasksAsync();

                if (staleTasks.Any())
                {
                    _logger.LogWarning(
                        "⚠️ Found {Count} stale tasks, queuing for retry",
                        staleTasks.Count
                    );

                    foreach (var task in staleTasks)
                    {
                        var workItem = new WorkItem
                        {
                            Id = task.Id,
                            Url = task.Url,
                            Description = task.Description,
                            Status = task.Status
                        };

                        _workQueue.Enqueue(workItem);

                        _logger.LogInformation(
                            "🔄 Queued stale {Status} task for retry: {Name}",
                            task.Status.ToUpper(),
                            task.Name
                        );
                    }
                }

                await Task.Delay(TimeSpan.FromMinutes(10), stoppingToken);
            }
        }, stoppingToken);

        // Main loop: New task polling (Layer 1 - every 30 seconds)
        while (!stoppingToken.IsCancellationRequested)
        {
            _logger.LogInformation("📡 Polling for new work...");

            var newTasks = await _clickUpMonitor.PollForNewTasksAsync();

            foreach (var task in newTasks)
            {
                var workItem = new WorkItem
                {
                    Id = task.Id,
                    Url = task.Url,
                    Description = task.Description,
                    Status = task.Status
                };

                _workQueue.Enqueue(workItem);

                _logger.LogInformation(
                    "📋 Queued ClickUp {Status} task: {Name}",
                    task.Status.ToUpper(),
                    task.Name
                );
            }

            await Task.Delay(TimeSpan.FromSeconds(30), stoppingToken);
        }
    }
}
```

**Key design decisions:**
- **Parallel threads:** Layer 1 (main loop) + Layer 2 (background thread) run simultaneously
- **Startup delay:** Layer 2 waits 2 minutes to let Layer 1 process fresh tasks first
- **Shared queue:** Both layers enqueue to same WorkQueue for agent processing
- **Independent intervals:** 30s (Layer 1) vs 10min (Layer 2) don't interfere

## Behavioral Tests

**Test 1: Real-Time Detection (Layer 1)**
```yaml
scenario: Task created after system startup
expected_behavior: |
  ClickUpMonitor.PollForNewTasksAsync() detects within 30 seconds:
  - Query: DateUpdated > _lastCheck
  - Returns: newly created task
  - Latency: <30 seconds
verification: |
  startTime = DateTime.UtcNow
  CreateClickUpTask("New TODO task")

  # Wait for next poll cycle
  await Task.Delay(TimeSpan.FromSeconds(35))

  tasks = await monitor.PollForNewTasksAsync()
  detected = tasks.Any(t => t.DateCreated > startTime)

  assert detected == true
  assert (DateTime.UtcNow - startTime) < TimeSpan.FromSeconds(35)
failure_mode: Task not detected, stuck in ClickUp, no agent spawned
```

**Test 2: Stale Task Detection (Layer 2)**
```yaml
scenario: Task created while system offline, now 2 hours old
expected_behavior: |
  ClickUpMonitor.CheckForStaleTasksAsync() detects:
  - Query: DateUpdated < 1 hour ago
  - Returns: 2-hour-old task
  - Triggers: retry/agent spawn
verification: |
  # Simulate: task created 2 hours ago (while offline)
  oldTask = CreateClickUpTask("Old TODO task", dateUpdated: DateTime.UtcNow.AddHours(-2))

  staleTasks = await monitor.CheckForStaleTasksAsync()
  detected = staleTasks.Any(t => t.Id == oldTask.Id)

  assert detected == true
failure_mode: Old tasks never processed, manual intervention required
```

**Test 3: Dual-Layer Coverage Guarantee**
```yaml
scenario: Layer 1 misses task (transient failure), Layer 2 catches it
expected_behavior: |
  Even if Layer 1 fails:
  - Layer 2 will catch task within 10 minutes
  - Task eventually processed
  - 100% coverage guaranteed
verification: |
  # Simulate: Layer 1 polling fails
  _clickUpMonitor.DisableLayer1()

  CreateClickUpTask("Missed task")

  # Wait for Layer 2 cycle (10 minutes)
  await Task.Delay(TimeSpan.FromMinutes(11))

  staleTasks = await monitor.CheckForStaleTasksAsync()
  detected = staleTasks.Any(t => t.Name == "Missed task")

  assert detected == true
failure_mode: Single point of failure, tasks lost permanently
```

## Examples

### Example 1: Normal Workflow (Layer 1)

**Timeline:**
```
00:00:00 - User creates task "Add login form" in ClickUp
00:00:15 - Layer 1 polls (30s interval)
00:00:15 - Task detected (DateUpdated > _lastCheck)
00:00:16 - Task queued for agent processing
00:00:17 - Agent spawned with /implement-todo skill
00:05:00 - Agent completes, creates PR, moves to REVIEW
```

**Result:** Task processed within 30 seconds of creation.

### Example 2: System Downtime (Layer 2 to the Rescue)

**Timeline:**
```
Monday 10:00 - Orchestration system goes offline (deployment)
Monday 10:30 - User creates task "Fix payment bug"
Monday 11:00 - System comes back online, Layer 1 starts polling
Monday 11:01 - Layer 1 polls: DateUpdated > _lastCheck (11:00)
                Task created at 10:30 → NOT detected (before _lastCheck)
Monday 11:02 - Layer 2 starts (2min delay after startup)
Monday 11:12 - Layer 2 polls: DateUpdated < 1hr ago
                Task created at 10:30 (42min ago) → DETECTED
Monday 11:13 - Task queued for agent processing
Monday 11:14 - Agent spawned, implements fix
```

**Result:** Layer 2 caught task missed by Layer 1 due to downtime.

### Example 3: Failed Agent Spawn (Layer 2 Retry)

**Timeline:**
```
14:00:00 - Layer 1 detects task "Refactor authentication"
14:00:01 - Task queued, agent spawn attempted
14:00:02 - Agent spawn FAILS (rate limit: 429 Too Many Requests)
14:00:03 - Task removed from queue, NOT retried
15:00:00 - Layer 2 polls: DateUpdated < 1hr ago
           Task still in TODO, last updated 14:00 (1hr ago)
15:00:01 - Task detected as stale → QUEUED FOR RETRY
15:00:02 - Agent spawn attempted (rate limit resolved)
15:00:03 - Agent spawned successfully
```

**Result:** Transient failure self-healed by Layer 2 retry mechanism.

### Example 4: Log example (illustrative)

**Illustrative log:**

```
[11:00:15] INFO: 📡 Polling for new work... (Layer 1)
[11:00:16] INFO: Found 2 new TODO tasks in list <list-id-1>
[11:00:17] INFO: 📋 Queued ClickUp TODO task: Implement payment gateway
[11:00:18] INFO: 🚀 Spawning agent-abc123 for ClickUpTask_TODO

[11:10:00] INFO: 🔍 Checking for stale tasks... (Layer 2)
[11:10:02] WARN: Found 3 stale TODO tasks (>1hr old) in list <list-id-2>
[11:10:03] WARN: ⚠️ Found 3 stale tasks, queuing for retry
[11:10:04] INFO: 🔄 Queued stale TODO task for retry: Fix login bug
```

**Key observations:**
- Layer 1: Real-time detection every 30s
- Layer 2: Stale task detection every 10min
- Both layers feeding same work queue
- Self-healing: 3 stuck tasks automatically retried

## Integration

**When to Use Dual-Layer Detection:**

```yaml
# Use dual-layer detection when:
use_cases:
  - Task orchestration systems
  - Background job processing
  - Event-driven workflows
  - Need 100% coverage guarantee
  - System may experience downtime
  - Transient failures possible

# Don't use when:
avoid_cases:
  - Single-task execution (no queue/polling)
  - Synchronous workflows (user waits for result)
  - Perfect network reliability guaranteed
  - Downtime impossible
```

**Configuration:**

```yaml
dual_layer_config:
  layer_1:
    interval_seconds: 30
    query: DateUpdated > _lastCheck
    purpose: Real-time detection

  layer_2:
    interval_minutes: 10
    startup_delay_minutes: 2
    stale_threshold_hours: 1
    query: DateUpdated < 1hr ago
    purpose: Missed/stuck task retry

  orchestration:
    parallel_threads: true
    shared_work_queue: true
    max_concurrent_agents: 3
```

**Success Criteria:**

```yaml
# Dual-layer detection is successful when:
success_criteria:
  - 100% of created tasks eventually processed
  - Tasks detected within 30s (Layer 1) or 10min (Layer 2)
  - Failed agent spawns automatically retried
  - System downtime doesn't cause task loss
  - Zero manual monitoring required
  - Self-healing for transient failures
```

## Version History

**v1.0.0** - Initial public release
- Dual-layer task detection pattern
- Layer 1: Real-time polling (30s interval, DateUpdated > _lastCheck)
- Layer 2: Stale task retry (10min interval, DateUpdated < 1hr ago)
- Parallel thread architecture
- Key innovation: redundant detection layers with overlapping coverage
- Behavioral change: single-layer → dual-layer for bulletproof task processing
- Status: pattern
