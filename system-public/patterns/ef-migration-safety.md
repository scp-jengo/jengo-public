---
name: ef-migration-safety
version: 1.0.0
weight: 2.5  # HIGH - PREVENTS DATA LOSS
status: pattern
incident: illustrative
---

# EF Core Migration Safety

**Production deployment requires different strategy than local development - cannot delete production database**

## Problem

Local development and production deployment have fundamentally different constraints for EF Core migrations:

**Local Development Strategy:**
- Migration has duplicate CreateTable? → Delete database, rerun all migrations ✅
- Fast iteration, zero risk (local data disposable)
- EF Core creates clean schema from scratch
- Works perfectly in development

**Production Deployment Trap:**
- Migration has duplicate CreateTable? → CANNOT delete production database ❌
- Real customer data exists, must be preserved
- Migration already applied? Need to check __EFMigrationsHistory
- Schema already has table? Need idempotency checks
- Editing applied migration → potential data loss without verification

**Example:**
- Migration `20260101000001_AddTokenBalanceAndTransactions` created `CreateTable("ScoreSnapshots")`
- Table ALREADY existed from earlier migration `20260101000001_AddScoreSnapshot`
- Local fix: Delete database + rerun migrations → works ✅
- Production problem: Database cannot be deleted → need different strategy ❌

**Inefficiency:**
- Deploy edited migration without checking production state → deployment fails
- No pre-flight verification → discover problems in production
- No idempotency checks → duplicate table errors
- No backup strategy → risk data loss
- Manual schema reconciliation → hours of debugging

**Root Cause:** Assume local behavior = production behavior. Production has constraints (cannot delete DB, must preserve data, migration history matters) that local development doesn't.

## Solution: Production Migration Safety Protocol

**Principle:** ALWAYS verify migration state and idempotency BEFORE deploying to production

```yaml
production_deployment_protocol:
  step_1_check_migration_history:
    - Query __EFMigrationsHistory for edited migration ID
    - Three scenarios: NOT applied (safe), FAILED (safe to retry), SUCCEEDED (needs reconciliation)

  step_2_verify_idempotency:
    - Check all CreateTable statements have IF NOT EXISTS
    - Check all AddColumn statements check column doesn't exist
    - Check all CreateIndex statements check index doesn't exist

  step_3_backup_before_deploy:
    - MANDATORY backup before any migration deployment
    - Test migration on backup copy first
    - Verify results before deploying to production

  step_4_post_deployment_verification:
    - Verify schema matches expectations
    - Check migration completed successfully
    - Validate data integrity

three_scenarios:
  scenario_a_not_applied:
    detection: "SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '<id>' returns 0 rows"
    action: "Safe to deploy edited migration - it hasn't been applied yet"

  scenario_b_failed:
    detection: "Migration failed during previous deployment attempt"
    action: "Safe to deploy edited migration - EF Core will retry"

  scenario_c_succeeded:
    detection: "SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '<id>' returns 1 row"
    action: "Migration already applied - check actual schema, may need manual reconciliation"
```

## Implementation

### 1. Pre-Deployment Checklist

**MANDATORY checks before deploying edited migration:**

```csharp
// Deployment Script (run BEFORE deploying)

// Step 1: Check migration history
var migrationId = "20260101000001_AddTokenBalanceAndTransactions";
var query = $@"
SELECT * FROM __EFMigrationsHistory
WHERE MigrationId = '{migrationId}'";

// Scenario A: 0 rows → Migration NOT applied yet (safe to deploy)
// Scenario B: Migration failed → Safe to retry
// Scenario C: 1 row → Migration SUCCEEDED (check schema before proceeding)

// Step 2: Verify idempotency for all operations
// Example: CreateTable should check table doesn't exist
migrationBuilder.Sql(@"
    IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots')
    BEGIN
        CREATE TABLE ScoreSnapshots (
            Id INT IDENTITY(1,1) PRIMARY KEY,
            -- columns...
        )
    END
");

// Step 3: Backup production database
// MANDATORY before any migration deployment
// Use SQL Server Management Studio or:
BACKUP DATABASE [ProductionDB] TO DISK = 'C:\Backups\ProductionDB_PreMigration.bak'

// Step 4: Test on backup copy
// Restore backup to test environment
// Run migration
// Verify schema and data
// If successful → deploy to production
```

### 2. Idempotency Pattern

**Make all migration operations idempotent:**

```csharp
// BAD: Non-idempotent (fails if table exists)
migrationBuilder.CreateTable(
    name: "ScoreSnapshots",
    columns: table => new
    {
        Id = table.Column<int>(nullable: false)
            .Annotation("SqlServer:Identity", "1, 1"),
        // ...
    });

// GOOD: Idempotent (checks if table exists first)
migrationBuilder.Sql(@"
    IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots')
    BEGIN
        CREATE TABLE ScoreSnapshots (
            Id INT IDENTITY(1,1) PRIMARY KEY,
            UserId INT NOT NULL,
            -- ...
        )
    END
");

// GOOD: Idempotent column addition
migrationBuilder.Sql(@"
    IF NOT EXISTS (
        SELECT * FROM sys.columns
        WHERE object_id = OBJECT_ID('Users') AND name = 'TokenBalance'
    )
    BEGIN
        ALTER TABLE Users ADD TokenBalance INT NOT NULL DEFAULT 0
    END
");

// GOOD: Idempotent index creation
migrationBuilder.Sql(@"
    IF NOT EXISTS (
        SELECT * FROM sys.indexes
        WHERE name = 'IX_Users_TokenBalance' AND object_id = OBJECT_ID('Users')
    )
    BEGIN
        CREATE INDEX IX_Users_TokenBalance ON Users(TokenBalance)
    END
");
```

### 3. Production Deployment Script

**Complete deployment workflow:**

```powershell
# Production Migration Deployment Script

# Step 1: Check migration status
$migrationId = "20260101000001_AddTokenBalanceAndTransactions"
$query = "SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '$migrationId'"
$result = Invoke-Sqlcmd -Query $query -ServerInstance "production-server" -Database "ProductionDB"

if ($result.Count -eq 0) {
    Write-Host "✅ Migration NOT applied yet - safe to deploy"
}
elseif ($result.Count -eq 1) {
    Write-Host "⚠️ Migration ALREADY applied - check schema manually"

    # Check if table exists
    $tableCheck = "SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots'"
    $tableExists = Invoke-Sqlcmd -Query $tableCheck -ServerInstance "production-server" -Database "ProductionDB"

    if ($tableExists) {
        Write-Host "❌ Table already exists - migration was successful, no action needed"
        exit
    }
    else {
        Write-Host "⚠️ Table missing despite migration applied - needs investigation"
    }
}

# Step 2: Backup database
Write-Host "Creating backup..."
$backupPath = "C:\Backups\ProductionDB_$(Get-Date -Format 'yyyyMMdd_HHmmss').bak"
Backup-SqlDatabase -ServerInstance "production-server" -Database "ProductionDB" -BackupFile $backupPath

# Step 3: Test on backup copy
Write-Host "Testing migration on backup copy..."
Restore-SqlDatabase -ServerInstance "test-server" -Database "ProductionDB_Test" -BackupFile $backupPath
# Run migration on test environment
dotnet ef database update --connection "Server=test-server;Database=ProductionDB_Test;..."

# Step 4: Verify test results
Write-Host "Verifying test migration results..."
$verifyQuery = "SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots'"
$testResult = Invoke-Sqlcmd -Query $verifyQuery -ServerInstance "test-server" -Database "ProductionDB_Test"

if ($testResult) {
    Write-Host "✅ Test migration successful - deploying to production"

    # Step 5: Deploy to production
    dotnet ef database update --connection "Server=production-server;Database=ProductionDB;..."

    # Step 6: Verify production deployment
    $prodVerify = Invoke-Sqlcmd -Query $verifyQuery -ServerInstance "production-server" -Database "ProductionDB"
    if ($prodVerify) {
        Write-Host "✅ Production deployment successful"
    }
    else {
        Write-Host "❌ Production deployment failed - rolling back"
        # Restore from backup
        Restore-SqlDatabase -ServerInstance "production-server" -Database "ProductionDB" -BackupFile $backupPath
    }
}
else {
    Write-Host "❌ Test migration failed - NOT deploying to production"
}
```

## Behavioral Tests

**Test 1: Detect Already-Applied Migration**
```yaml
scenario: Migration 20260101000001 already applied to production
expected_behavior: |
  Query __EFMigrationsHistory table
  Find migration ID exists (Scenario C)
  Check actual schema (table exists?)
  Do NOT deploy edited migration
  Recommend manual reconciliation OR no action needed
verification: |
  $result = Invoke-Sqlcmd -Query "SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '20260101000001'"
  assert $result.Count -eq 1

  $tableExists = Invoke-Sqlcmd -Query "SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots'"
  assert $tableExists -ne $null

  # Action: Do not deploy edited migration (table already exists)
failure_mode: Deploy anyway, get duplicate table error, deployment fails
```

**Test 2: Idempotent Migration on Fresh Database**
```yaml
scenario: Deploy idempotent migration to database that doesn't have table
expected_behavior: |
  IF NOT EXISTS check passes (table doesn't exist)
  CREATE TABLE executes
  Migration succeeds
  Schema created correctly
verification: |
  # Before migration
  assert (Invoke-Sqlcmd "SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots'") -eq $null

  # Run migration with idempotent CreateTable
  dotnet ef database update

  # After migration
  assert (Invoke-Sqlcmd "SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots'") -ne $null
failure_mode: Non-idempotent CreateTable, fails if table already exists
```

**Test 3: Idempotent Migration on Existing Schema**
```yaml
scenario: Deploy idempotent migration to database that ALREADY has table
expected_behavior: |
  IF NOT EXISTS check fails (table exists)
  CREATE TABLE skipped
  Migration succeeds (no error)
  Existing schema unchanged
verification: |
  # Create table manually first
  Invoke-Sqlcmd "CREATE TABLE ScoreSnapshots (Id INT PRIMARY KEY)"

  # Run migration with idempotent CreateTable
  dotnet ef database update

  # Verify no error, table still exists, no duplicate
  assert (Invoke-Sqlcmd "SELECT COUNT(*) FROM sys.tables WHERE name = 'ScoreSnapshots'").Column1 -eq 1
failure_mode: Non-idempotent CreateTable throws error "table already exists"
```

## Examples

### Example 1: a web platform Incident (example)

**Migration File:** `20260101000001_AddTokenBalanceAndTransactions.cs`

**Problem Code (Non-Idempotent):**
```csharp
migrationBuilder.CreateTable(
    name: "ScoreSnapshots",
    columns: table => new
    {
        Id = table.Column<int>(nullable: false)
            .Annotation("SqlServer:Identity", "1, 1"),
        UserId = table.Column<int>(nullable: false),
        Url = table.Column<string>(maxLength: 2048, nullable: false),
        Score = table.Column<int>(nullable: false),
        CreatedAt = table.Column<DateTime>(nullable: false)
    },
    constraints: table =>
    {
        table.PrimaryKey("PK_ScoreSnapshots", x => x.Id);
    });
```

**Issue:**
- Table `ScoreSnapshots` ALREADY existed from migration `20260101000001_AddScoreSnapshot`
- CreateTable fails with "There is already an object named 'ScoreSnapshots' in the database"

**Local Fix (Works):**
```powershell
# Delete local database
dotnet ef database drop --force

# Rerun all migrations
dotnet ef database update
# Result: ✅ Works perfectly (clean slate)
```

**Production Problem:**
- Cannot delete production database (has real customer data)
- Need to verify migration state first
- Need idempotent migration

**Production Fix:**
```csharp
// Step 1: Check if migration already applied
var migrationExists = await _context.Database
    .ExecuteSqlRawAsync(@"
        SELECT * FROM __EFMigrationsHistory
        WHERE MigrationId = '20260101000001_AddTokenBalanceAndTransactions'
    ");

// Result: Migration NOT applied yet (Scenario A)
// Safe to deploy edited migration

// Step 2: Edit migration to be idempotent
protected override void Up(MigrationBuilder migrationBuilder)
{
    migrationBuilder.Sql(@"
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots')
        BEGIN
            CREATE TABLE ScoreSnapshots (
                Id INT IDENTITY(1,1) PRIMARY KEY,
                UserId INT NOT NULL,
                Url NVARCHAR(2048) NOT NULL,
                Score INT NOT NULL,
                CreatedAt DATETIME2 NOT NULL
            )
        END
    ");

    // Or if table already exists, just remove CreateTable entirely
    // (since earlier migration already created it)
}

// Step 3: Deploy to production
dotnet ef database update
// Result: ✅ No error (idempotent)
```

### Example 2: Safe Column Addition

**Non-Idempotent (Bad):**
```csharp
migrationBuilder.AddColumn<int>(
    name: "TokenBalance",
    table: "Users",
    nullable: false,
    defaultValue: 0);
```

**Idempotent (Good):**
```csharp
migrationBuilder.Sql(@"
    IF NOT EXISTS (
        SELECT * FROM sys.columns
        WHERE object_id = OBJECT_ID('Users') AND name = 'TokenBalance'
    )
    BEGIN
        ALTER TABLE Users ADD TokenBalance INT NOT NULL DEFAULT 0
    END
");
```

**Why:** If migration runs twice (deployment retry), non-idempotent version fails with "column already exists". Idempotent version succeeds silently.

### Example 3: Three-Scenario Decision Tree

**Scenario A - Migration NOT Applied:**
```sql
-- Check
SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '20260101000001';
-- Result: 0 rows

-- Decision: Safe to deploy edited migration
-- Action: Deploy normally with dotnet ef database update
```

**Scenario B - Migration FAILED:**
```sql
-- Check
SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '20260101000001';
-- Result: 0 rows (migration failed before recording)

-- Check application logs for error
-- Decision: Safe to deploy edited migration (EF Core will retry)
-- Action: Fix migration error, deploy with dotnet ef database update
```

**Scenario C - Migration SUCCEEDED:**
```sql
-- Check migration history
SELECT * FROM __EFMigrationsHistory WHERE MigrationId = '20260101000001';
-- Result: 1 row (migration applied successfully)

-- Check actual schema
SELECT * FROM sys.tables WHERE name = 'ScoreSnapshots';
-- Result: Table exists

-- Decision: Migration already applied and succeeded
-- Action: No deployment needed (schema already correct)
--   OR: Manual schema reconciliation if edited migration differs
```

## Integration

**When to Use Production Migration Safety:**

```yaml
# MANDATORY for:
use_cases:
  - ANY edited migration deployment to production
  - ANY migration deployment after initial schema creation
  - ANY migration that touches existing tables
  - ANY migration deployment to database with real data

# Pre-deployment checklist:
checklist:
  - [ ] Check __EFMigrationsHistory for migration status
  - [ ] Verify all operations are idempotent (IF NOT EXISTS)
  - [ ] Backup production database
  - [ ] Test migration on backup copy
  - [ ] Verify schema after test deployment
  - [ ] Deploy to production
  - [ ] Verify schema after production deployment

# Three scenarios:
scenarios:
  scenario_a_not_applied:
    - Migration ID not in __EFMigrationsHistory
    - Safe to deploy edited migration

  scenario_b_failed:
    - Migration ID not in __EFMigrationsHistory
    - Application logs show previous failure
    - Safe to deploy fixed migration

  scenario_c_succeeded:
    - Migration ID exists in __EFMigrationsHistory
    - Check actual schema
    - May need manual reconciliation if edited migration differs
```

**Success Criteria:**

```yaml
# Production deployment is successful when:
success_criteria:
  - Migration history checked before deployment
  - All operations are idempotent
  - Backup created before deployment
  - Migration tested on backup copy first
  - Schema verified after production deployment
  - Zero data loss
  - Zero deployment failures from duplicate operations
```

## Version History

**v1.0.0** - Initial public release
- EF Core migration safety pattern for production deployments
- Migration 20260101000001 created duplicate ScoreSnapshots table
- Table already existed from migration 20260101000001
- Local fix: delete DB + rerun (works)
- Production fix: check migration history + idempotency + backup
- Key innovation: Three-scenario decision tree (NOT applied, FAILED, SUCCEEDED)
- Behavioral change: ALWAYS check __EFMigrationsHistory before deploying edited migrations
- Pre-deployment checklist: 6 mandatory steps
- Idempotency pattern: IF NOT EXISTS for all operations
- Backup strategy: MANDATORY before any production migration
- Post-deployment verification: Schema validation
- Status: pattern
