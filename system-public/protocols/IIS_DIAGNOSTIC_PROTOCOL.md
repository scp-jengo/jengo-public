# IIS Diagnostic Protocol

**Version:** 1.0
**Created:** 2026-05-21
**Context:** Systematic approach to diagnosing IIS/ASP.NET Core deployment issues
**Trigger:** Production website returning errors (404, 500, 503) or unavailable

---

## Purpose

Provide a systematic, layered diagnostic approach for troubleshooting IIS deployments on Windows servers, especially for ASP.NET Core + SPA applications.

---

## Prerequisites

- SSH access to target Windows server
- Administrator credentials
- Python with `paramiko` library (for automated diagnostics)
- Basic PowerShell knowledge

---

## Diagnostic Layers

Execute diagnostics in sequence. Each layer builds context for the next.

### Layer 1: IIS Infrastructure

**Goal:** Verify IIS service, websites, and app pools exist and are running.

**PowerShell Commands:**
```powershell
# List all websites
Get-Website | Select-Object Name, State, PhysicalPath, Bindings

# Check specific website
Get-Website -Name 'site.example.com' | Format-List *

# Check app pool status
Get-WebAppPoolState -Name 'AppPoolName'

# List all app pools
Get-ChildItem IIS:\AppPools | Select-Object Name, State

# Check bindings
Get-WebBinding -Name 'site.example.com'
```

**Red flags:**
- Website State = Stopped
- App Pool Value = Stopped
- No bindings for expected domain
- PhysicalPath doesn't match expected location

**Actions:**
- If stopped: `Start-Website -Name 'sitename'`
- If app pool stopped: `Start-WebAppPool -Name 'poolname'`
- If misconfigured: Document actual vs. expected paths

---

### Layer 2: File System

**Goal:** Verify deployed files exist and are recent.

**PowerShell Commands:**
```powershell
# Check if deployment path exists
Test-Path 'C:\inetpub\sitename'

# List deployment contents
Get-ChildItem 'C:\inetpub\sitename' -Recurse -Depth 1 | Select-Object FullName, Length, LastWriteTime

# Check for critical files (ASP.NET Core)
Test-Path 'C:\inetpub\sitename\YourApp.dll'
Test-Path 'C:\inetpub\sitename\web.config'

# For SPA frontends
Test-Path 'C:\inetpub\sitename\wwwroot\index.html'
Test-Path 'C:\inetpub\sitename\wwwroot\assets'
```

**Red flags:**
- Physical path doesn't exist
- DLL files missing or very old (LastWriteTime)
- For SPAs: Missing wwwroot folder
- For SPAs: Empty wwwroot or missing index.html

**Actions:**
- If files missing: Redeploy application
- If wwwroot missing for SPA: Deploy frontend separately
- Document actual file timestamps vs. expected deployment date

---

### Layer 3: Application Logs

**Goal:** Identify runtime errors, startup failures, configuration issues.

**PowerShell Commands:**
```powershell
# ASP.NET Core stdout logs
Get-Content 'C:\inetpub\sitename\logs\stdout_*.log' -Tail 50

# Windows Event Logs (IIS)
Get-EventLog -LogName Application -Source 'IIS*' -Newest 20 | Select-Object TimeGenerated, Message

# Windows Event Logs (ASP.NET Core Module)
Get-EventLog -LogName Application -Source 'ASP.NET Core*' -Newest 20
```

**Key error patterns:**
```
"The WebRootPath was not found: {path}\wwwroot"
→ Frontend not deployed for SPA application

"Failed to start application"
→ Check DLL dependencies, .NET runtime version

"HTTP Error 500.30 - ASP.NET Core app failed to start"
→ Check appsettings.json, database connection strings

"Neither user profile nor HKLM registry available"
→ App pool identity permissions issue
```

**Actions:**
- Check log timestamps (are logs recent?)
- Search for ERROR or FAIL keywords
- Note warnings about missing paths
- Check if app is restarting repeatedly (crash loop)

---

### Layer 4: Runtime Testing

**Goal:** Test actual HTTP responses from localhost.

**PowerShell Commands:**
```powershell
# Test root endpoint
Invoke-WebRequest -Uri 'http://localhost:80' -Headers @{Host='site.example.com'} -UseBasicParsing

# Test specific endpoint
Invoke-WebRequest -Uri 'http://localhost:80/api/health' -Headers @{Host='site.example.com'} -UseBasicParsing

# Test static file (SPA)
Invoke-WebRequest -Uri 'http://localhost:80/index.html' -Headers @{Host='site.example.com'} -UseBasicParsing
```

**Response interpretation:**
- **200 OK:** Endpoint working
- **404 Not Found:** Route doesn't exist OR static file missing
- **500 Internal Server Error:** Application error (check logs)
- **503 Service Unavailable:** App pool stopped or failed to start

**For 404 errors:**
- If API endpoints work but `/` returns 404 → Missing frontend
- If all endpoints return 404 → App not starting, check logs
- If static files return 404 → wwwroot not configured or empty

---

### Layer 5: External Validation

**Goal:** Verify external HTTPS access works.

**From diagnostic machine:**
```python
import requests
response = requests.get('https://site.example.com/', verify=False)
print(f"Status: {response.status_code}")
print(f"Content-Length: {len(response.content)}")
```

**Check:**
- SSL certificate validity (if verify=True fails → cert issue)
- DNS resolution (does domain resolve to correct IP?)
- Firewall rules (can external traffic reach port 443?)
- Response content (is it serving correct HTML?)

---

## Common Failure Patterns

### Pattern 1: SPA Frontend Not Deployed

**Symptoms:**
- Backend API endpoints work (e.g., `/api/...` returns data)
- Root `/` returns 404
- Log warning: "WebRootPath was not found"

**Root cause:**
Full-stack app (ASP.NET Core + React/Vue/Angular) requires TWO deployments:
1. Backend API → root directory
2. Frontend SPA build → wwwroot subdirectory

**Solution:**
```bash
# Build frontend
cd frontend
npm run build

# Deploy dist/ contents to wwwroot on server
# (via SFTP, copy, deployment script)
```

**Prevention:**
- Create unified deployment script handling both components
- Add deployment checklist: Backend ✓ Frontend ✓
- Monitor for wwwroot existence in post-deployment checks

---

### Pattern 2: App Pool Crash Loop

**Symptoms:**
- Website shows 503 Service Unavailable
- Event logs show repeated "Application failed to start"
- App pool state flickers between Starting and Stopped

**Root causes:**
- Missing/incorrect configuration (appsettings.json)
- Database connection failure
- Missing dependencies (.NET runtime, native libraries)
- Permissions issue (app pool identity can't access files/DB)

**Diagnostic steps:**
1. Check stdout logs for startup errors
2. Verify appsettings.json exists and is valid JSON
3. Test database connection string manually
4. Check app pool identity and file permissions
5. Verify correct .NET runtime installed

**Solution:**
- Fix configuration errors
- Grant app pool identity necessary permissions
- Install missing runtimes/dependencies

---

### Pattern 3: Documentation Drift

**Symptoms:**
- Documented deployment paths don't match reality
- Confusion about where files should be deployed
- "Expected path X, found path Y"

**Root cause:**
Documentation written during planning phase, actual deployment evolved differently.

**Solution:**
1. **Never trust documentation alone** for production systems
2. Always verify actual paths:
   ```powershell
   Get-Website -Name 'sitename' | Select-Object PhysicalPath
   ```
3. Update documentation after deployment changes
4. Use infrastructure-as-code to enforce consistency

---

## Automated Diagnostic Tool

**Tool:** `iis_diagnostics.py` (not included in this repository) (paramiko-based)

**Usage:**
```python
import paramiko

def diagnose_iis(host, username, password, site_name):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(host, username=username, password=password)

    commands = {
        "Website Status": f"Get-Website -Name '{site_name}'",
        "App Pool": f"Get-WebAppPoolState -Name '{site_name}'",
        "Bindings": f"Get-WebBinding -Name '{site_name}'",
        "Files": f"Get-ChildItem 'C:\\inetpub\\{site_name}' -Recurse -Depth 1",
        "Logs": f"Get-Content 'C:\\inetpub\\{site_name}\\logs\\stdout_*.log' -Tail 50"
    }

    for name, cmd in commands.items():
        stdin, stdout, stderr = ssh.exec_command(f'powershell -Command "{cmd}"')
        print(f"=== {name} ===")
        print(stdout.read().decode('utf-8'))

    ssh.close()
```

**Advantages:**
- Programmatic execution (no interactive prompts)
- Parallel command execution possible
- Clean output parsing
- Reusable across projects

---

## Remediation Actions

### For Missing Frontend (SPA)

```python
# deploy_frontend.py
import paramiko

ssh = paramiko.SSHClient()
ssh.connect(host, username, password)

# Create wwwroot
ssh.exec_command('powershell -Command "New-Item -ItemType Directory -Path \'C:\\inetpub\\sitename\\wwwroot\' -Force"')

# Upload files via SFTP
sftp = ssh.open_sftp()
for file in os.listdir('dist/'):
    sftp.put(f'dist/{file}', f'C:/inetpub/sitename/wwwroot/{file}')
sftp.close()

# Recycle app pool
ssh.exec_command('powershell -Command "Restart-WebAppPool -Name \'sitename\'"')
```

### For App Pool Issues

```powershell
# Stop app pool
Stop-WebAppPool -Name 'AppPoolName'

# Clear temp files
Remove-Item 'C:\Windows\Temp\*' -Recurse -Force -ErrorAction SilentlyContinue

# Start app pool
Start-WebAppPool -Name 'AppPoolName'

# Monitor startup
Get-EventLog -LogName Application -Source 'IIS*' -Newest 5
```

### For Configuration Errors

1. Backup current config:
   ```powershell
   Copy-Item 'C:\inetpub\sitename\appsettings.json' 'C:\inetpub\sitename\appsettings.json.backup'
   ```

2. Edit configuration (fix connection strings, keys, etc.)

3. Validate JSON syntax

4. Recycle app pool

---

## Post-Resolution

### Verification Checklist

- [ ] Website returns HTTP 200 on root endpoint
- [ ] API endpoints respond correctly
- [ ] Static assets load (CSS, JS for SPAs)
- [ ] No errors in stdout logs
- [ ] No errors in Event Viewer
- [ ] External HTTPS access works
- [ ] SSL certificate valid (if applicable)

### Documentation Updates

- [ ] Update your project inventory with correct paths
- [ ] Document any path discrepancies found
- [ ] Update deployment procedures if process changed
- [ ] Add to incident log (what failed, why, how fixed)

### Monitoring

- [ ] Monitor website for 24 hours post-fix
- [ ] Check logs daily for first week
- [ ] Set up automated health checks (if not already present)
- [ ] Alert on 503/500 errors

---

## Meta-Learnings

**From a production 404 incident:**

1. **Full-stack apps need full-stack deployments** - Don't assume backend deployment includes frontend
2. **Logs reveal root cause instantly** - "WebRootPath not found" was the key clue
3. **Paramiko > subprocess SSH** - Avoids hanging password prompts, cleaner automation
4. **Verify, don't trust docs** - Production paths differed from documentation
5. **Systematic beats ad-hoc** - Layered diagnostic approach finds issues faster

**Efficiency:** Systematic approach resolved production issue in 45 minutes (diagnostic 30min, fix 15min).

**Reusability:** This protocol applies to ALL IIS/ASP.NET Core deployments, not just one app.

---

## References

- **Related:** Microsoft IIS documentation, ASP.NET Core deployment guides

---

**Protocol status:** Design / experimental
**Next review:** After next IIS incident or quarterly
