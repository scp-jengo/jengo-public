---
name: automation-invariants-hardcoding
version: 1.0.0
weight: 3.0  # FOUNDATIONAL - CRITICAL DATA BOUNDARIES
status: pattern
incident: illustrative
---

# Automation Invariants Hardcoding

**Critical data boundaries require triple-layer protection: hardcoded constant + startup validation + read-only UI**

## Problem

Automation systems that cross critical data boundaries create catastrophic risks:

**Problem 1: Wrong Project Query**
- ClickUp orchestration queried a client project
- Should query THE INTERNAL PROJECTS folder (INTERNAL_FOLDER_ID)
- User correction: "Queried wrong project - client instead of internal"
- Data boundary crossing detected before harm occurred

**Problem 2: Privacy and Trust Violation**
- Agents spawned for client project tasks
- Internal automation accessing client data
- Privacy breach potential
- Client trust violation
- Confusion about which tasks orchestration handles

**Problem 3: Configuration Without Protection**
- InternalProjectsFolderId in appsettings.json
- No validation, no override, no protection
- One typo = system queries wrong projects
- Silent failure mode (works but wrong)

**Inefficiency:**
- Manual config changes can break critical boundaries
- No self-correction when config wrong
- No visual emphasis on critical settings
- Trust breakdown when boundary crossed

**Root Cause:** Configuration without hardcoded validation allows accidental data boundary crossing. Need multiple protective layers for critical automation invariants.

## Solution: Triple-Layer Protection

**Principle:** Critical boundaries require hardcoded constant + startup validation + read-only UI

```yaml
triple_layer_protection:
  layer_1_hardcoded_constant:
    - Define constant in code (not config)
    - Cannot be accidentally changed via config
    - Serves as source of truth
    - Self-documenting via naming

  layer_2_startup_validation:
    - Read config value
    - Compare to hardcoded constant
    - If mismatch: log violation + override to constant
    - Self-correcting even when config wrong

  layer_3_readonly_ui:
    - Display field as read-only
    - Visual emphasis (bold, color, special font)
    - User can see but cannot edit
    - Reinforces "this is critical, don't change"

critical_boundaries:
  - internal_vs_external: "Internal projects vs client projects"
  - production_vs_test: "Production data vs test data"
  - personal_vs_client: "Personal data vs client data"
  - read_vs_write: "Read-only vs destructive operations"
```

## Implementation

### 1. Layer 1: Hardcoded Constant

**Define constant as source of truth:**

```csharp
// Orchestrator/ClickUpMonitor.cs

public class ClickUpMonitor
{
    // Layer 1: HARDCODED CONSTANT - Cannot be accidentally changed
    private const string INTERNAL_FOLDER_CONST = "INTERNAL_FOLDER_ID";

    private readonly string _internalFolderId;
    private readonly ILogger<ClickUpMonitor> _logger;

    public ClickUpMonitor(IConfiguration config, ILogger<ClickUpMonitor> logger)
    {
        _logger = logger;

        // Layer 2: Startup validation (see below)
        _internalFolderId = ValidateInternalFolderId(config);
    }

    private string ValidateInternalFolderId(IConfiguration config)
    {
        var configuredFolder = config["InternalProjectsFolderId"] ?? INTERNAL_FOLDER_CONST;

        if (configuredFolder != INTERNAL_FOLDER_CONST)
        {
            _logger.LogError(
                "⚠️ VIOLATION DETECTED: InternalProjectsFolderId is {ConfiguredFolder}, " +
                "but the internal folder is {SacredFolder}. " +
                "Overriding to the internal folder to prevent querying wrong projects.",
                configuredFolder,
                INTERNAL_FOLDER_CONST);

            return INTERNAL_FOLDER_CONST;
        }

        _logger.LogInformation(
            "✅ VALIDATION PASSED: InternalProjectsFolderId matches the internal folder ({Folder})",
            INTERNAL_FOLDER_CONST);

        return INTERNAL_FOLDER_CONST;
    }
}
```

**Why hardcoded constant:**
- Source of truth lives in code, not config
- Cannot be accidentally changed via appsettings.json
- Self-documenting via meaningful name (INTERNAL_FOLDER_CONST)
- Compiler enforces consistency
- Version controlled with code

### 2. Layer 2: Startup Validation

**Self-correct on every startup:**

```csharp
private string ValidateInternalFolderId(IConfiguration config)
{
    var configuredFolder = config["InternalProjectsFolderId"] ?? INTERNAL_FOLDER_CONST;

    // CRITICAL: Always compare config to hardcoded constant
    if (configuredFolder != INTERNAL_FOLDER_CONST)
    {
        // Log violation (makes it visible in logs)
        _logger.LogError(
            "⚠️ VIOLATION DETECTED: InternalProjectsFolderId is {ConfiguredFolder}, " +
            "but the internal folder is {SacredFolder}. " +
            "Overriding to the internal folder to prevent querying wrong projects.",
            configuredFolder,
            INTERNAL_FOLDER_CONST);

        // OVERRIDE to correct value (self-correcting)
        return INTERNAL_FOLDER_CONST;
    }

    // Log success (confirms validation happened)
    _logger.LogInformation(
        "✅ VALIDATION PASSED: InternalProjectsFolderId matches the internal folder ({Folder})",
        INTERNAL_FOLDER_CONST);

    return INTERNAL_FOLDER_CONST;
}
```

**Why startup validation:**
- Runs on every application start
- Detects config drift immediately
- Logs violations (makes them visible)
- Self-corrects automatically
- Prevents silent failure

### 3. Layer 3: Read-Only UI

**Visual emphasis prevents user editing:**

```csharp
// Orchestrator/SettingsForm.cs

public class SettingsForm : Form
{
    private TextBox _txtInternalFolderId;

    private void InitializeInternalFolderIdField()
    {
        // Layer 3: Read-only UI with visual emphasis
        _txtInternalFolderId = new TextBox
        {
            Location = new Point(200, 120),
            Size = new Size(300, 25),

            // READ-ONLY: Cannot be edited by user
            ReadOnly = true,
            BackColor = SystemColors.Control,

            // VISUAL EMPHASIS: Bold, green, special font
            Text = "INTERNAL_FOLDER_ID",  // the internal folder
            ForeColor = Color.DarkGreen,
            Font = new Font("Consolas", 10F, FontStyle.Bold),

            // Tooltip explains why read-only
            ToolTip = "THE INTERNAL PROJECTS FOLDER (hardcoded, cannot be changed)"
        };

        this.Controls.Add(_txtInternalFolderId);
    }
}
```

**Why read-only UI:**
- User can SEE the value (transparency)
- User CANNOT edit the value (protection)
- Visual emphasis (bold, color, font) signals importance
- Tooltip explains why it's read-only
- Reinforces "this is critical, don't touch"

## Behavioral Tests

**Test 1: Config Mismatch Detection**
```yaml
scenario: Manually change appsettings.json to wrong folder ID
expected_behavior: |
  Startup validation detects mismatch
  Error logged: "VIOLATION DETECTED: ... Overriding to the internal folder"
  System uses INTERNAL_FOLDER_CONST despite config
  Queries correct internal projects folder
verification: |
  # Change config
  appsettings.json: "InternalProjectsFolderId": "EXTERNAL_FOLDER_ID"  # Wrong (a client project)

  # Start application
  dotnet run

  # Verify log
  assert logs.Contains("⚠️ VIOLATION DETECTED")
  assert logs.Contains("INTERNAL_FOLDER_ID")  # INTERNAL_FOLDER_CONST

  # Verify behavior
  assert queryFolder == "INTERNAL_FOLDER_ID"  # Overridden to correct
failure_mode: Uses wrong folder from config, queries client projects
```

**Test 2: Read-Only UI Prevention**
```yaml
scenario: User tries to edit InternalProjectsFolderId in settings UI
expected_behavior: |
  Field is read-only (grayed out)
  Click has no effect
  Keyboard input ignored
  Tooltip explains why
verification: |
  # Open settings form
  settingsForm.Show()

  # Try to edit field
  _txtInternalFolderId.Focus()
  SendKeys("{HOME}{DELETE}{DELETE}123")

  # Verify no change
  assert _txtInternalFolderId.Text == "INTERNAL_FOLDER_ID"
  assert _txtInternalFolderId.ReadOnly == true
failure_mode: User edits field, changes folder ID, breaks boundary
```

**Test 3: Self-Correction After Manual Config Change**
```yaml
scenario: Config manually changed while app running, app restarted
expected_behavior: |
  First run: Validation passes (config correct)
  Manual config change: InternalProjectsFolderId = "wrong"
  Second run: Violation detected, override, correct folder used
verification: |
  # First run
  dotnet run
  assert logs.Contains("✅ VALIDATION PASSED")
  dotnet stop

  # Manually change config
  appsettings.json: "InternalProjectsFolderId": "999999999999"

  # Second run
  dotnet run
  assert logs.Contains("⚠️ VIOLATION DETECTED")
  assert queryFolder == "INTERNAL_FOLDER_ID"  # Self-corrected
failure_mode: Second run uses wrong folder, no detection, boundary crossed
```

## Examples

### Example 1: ClickUp Orchestration (example)

**Problem:**
- Orchestration system queries ClickUp for TODO tasks
- Should query folder INTERNAL_FOLDER_ID (THE INTERNAL PROJECTS)
- Accidentally queried folder EXTERNAL_FOLDER_ID (a client project)
- Would have spawned agents for client tasks (privacy violation)

**Solution Applied:**
```csharp
// Before: Config without protection
var folderId = config["InternalProjectsFolderId"];
var tasks = clickUp.GetTasks(folderId);  // Used wrong folder if config wrong

// After: Triple-layer protection
private const string INTERNAL_FOLDER_CONST = "INTERNAL_FOLDER_ID";

private string ValidateInternalFolderId(IConfiguration config)
{
    var configured = config["InternalProjectsFolderId"] ?? INTERNAL_FOLDER_CONST;

    if (configured != INTERNAL_FOLDER_CONST)
    {
        _logger.LogError("VIOLATION: {Wrong} != {Right}. Overriding.", configured, INTERNAL_FOLDER_CONST);
        return INTERNAL_FOLDER_CONST;
    }

    return INTERNAL_FOLDER_CONST;
}

// UI: Read-only field with visual emphasis
_txtInternalFolderId.ReadOnly = true;
_txtInternalFolderId.Text = "INTERNAL_FOLDER_ID";
_txtInternalFolderId.Font = new Font("Consolas", 10F, FontStyle.Bold);
_txtInternalFolderId.ForeColor = Color.DarkGreen;
```

**Result:**
- Config can say wrong folder → validation overrides to correct
- User sees field but cannot edit → prevents accidents
- Every startup logs validation → makes violations visible
- Data boundary protected by 3 independent layers

### Example 2: Production vs Test Database

**Scenario:** Automation that sends emails to real customers

```csharp
// Critical boundary: production vs test database
private const string PRODUCTION_DB = "Server=prod.db.com;Database=Customers";
private const string TEST_DB = "Server=localhost;Database=CustomersTest";

public class EmailAutomation
{
    private readonly string _connectionString;

    public EmailAutomation(IConfiguration config, IHostEnvironment env)
    {
        // Layer 1: Hardcoded constants
        var configuredDb = config.GetConnectionString("CustomerDb");

        // Layer 2: Startup validation
        if (env.IsProduction())
        {
            if (configuredDb != PRODUCTION_DB)
            {
                _logger.LogError("VIOLATION: Production env but DB is {Wrong}, should be {Right}",
                    configuredDb, PRODUCTION_DB);
                _connectionString = PRODUCTION_DB;  // Override
            }
            else
            {
                _connectionString = PRODUCTION_DB;
            }
        }
        else  // Development/Staging
        {
            if (configuredDb == PRODUCTION_DB)
            {
                _logger.LogError("VIOLATION: Non-production env but DB is PRODUCTION. Overriding to TEST.");
                _connectionString = TEST_DB;  // Override (safety)
            }
            else
            {
                _connectionString = TEST_DB;
            }
        }
    }

    public void SendEmails()
    {
        // Will NEVER accidentally send to production customers from test environment
        // Will NEVER accidentally send to test customers from production environment
        using var conn = new SqlConnection(_connectionString);
        // ...
    }
}
```

### Example 3: Compliance - GDPR Data Retention

**Scenario:** Automated deletion of personal data after retention period

```csharp
// Critical boundary: read-only reports vs destructive deletion
private const int GDPR_RETENTION_DAYS = 730;  // example value only: set it per your own retention policy

public class GdprComplianceAutomation
{
    private readonly int _retentionDays;

    public GdprComplianceAutomation(IConfiguration config)
    {
        // Layer 1: Hardcoded constant
        var configured = config.GetValue<int>("GdprRetentionDays", GDPR_RETENTION_DAYS);

        // Layer 2: Startup validation
        if (configured != GDPR_RETENTION_DAYS)
        {
            _logger.LogError(
                "VIOLATION: GDPR retention configured as {Wrong} days, but legal requirement is {Right} days. " +
                "Overriding to legal requirement to ensure compliance.",
                configured, GDPR_RETENTION_DAYS);

            _retentionDays = GDPR_RETENTION_DAYS;  // Override to comply with law
        }
        else
        {
            _retentionDays = GDPR_RETENTION_DAYS;
        }
    }

    public void DeleteExpiredPersonalData()
    {
        var cutoffDate = DateTime.UtcNow.AddDays(-_retentionDays);

        // Will ALWAYS use 730 days even if config says different
        // Prevents compliance violation from config typo
        _db.PersonalData.Where(p => p.CreatedAt < cutoffDate).ExecuteDelete();
    }
}
```

## Integration

**When to Use Triple-Layer Protection:**

```yaml
# Use triple-layer when automation involves:
use_cases:
  critical_data_boundaries:
    - Internal vs external (personal vs client data)
    - Production vs test (real customers vs test data)
    - Read vs write (reports vs destructive operations)

  irreversible_actions:
    - Data deletion (GDPR compliance)
    - Email/notification sending (cannot unsend)
    - Payment processing (financial transactions)
    - Deployment operations (production changes)

  compliance_requirements:
    - GDPR retention periods
    - Financial regulations (audit trails)
    - Access control policies
    - Industry certifications (ISO, SOC2)

# Don't use when:
avoid_cases:
  - Non-critical config (UI themes, page sizes)
  - User preferences (customizable settings)
  - Development-only settings (debug flags)
  - Easily reversible operations
```

**Implementation Checklist:**

```yaml
triple_layer_checklist:
  layer_1_hardcoded_constant:
    - [ ] Define constant in code (not config)
    - [ ] Use meaningful name (INTERNAL_FOLDER_CONST, PRODUCTION_DB)
    - [ ] Add comment explaining why hardcoded

  layer_2_startup_validation:
    - [ ] Read config value
    - [ ] Compare to hardcoded constant
    - [ ] Log violation if mismatch
    - [ ] Override to constant (self-correct)
    - [ ] Log success if match

  layer_3_readonly_ui:
    - [ ] Display field as read-only
    - [ ] Add visual emphasis (bold, color, font)
    - [ ] Add tooltip explaining why read-only
    - [ ] Test: verify editing blocked
```

**Success Criteria:**

```yaml
# Protection is successful when:
success_criteria:
  - Config mismatch detected on startup
  - Violation logged with details
  - System overrides to correct value
  - Boundary never crossed despite wrong config
  - User sees value but cannot edit in UI
  - Zero manual intervention needed
```

## Version History

**v1.0.0** - Initial public release
- Automation invariants hardcoding pattern
- Based on ClickUp orchestration incident (example)
- User correction: queried a client project (EXTERNAL_FOLDER_ID) instead of internal projects (INTERNAL_FOLDER_ID)
- Solution: Triple-layer protection (hardcoded constant + startup validation + read-only UI)
- Key innovation: Self-correcting validation prevents boundary crossing even when config wrong
- Behavioral change: Critical automation boundaries protected by multiple independent layers
- Generalizes to: irreversible actions, compliance requirements, any critical data boundary
- Example: Would have spawned agents for client tasks without this protection
- Status: pattern
