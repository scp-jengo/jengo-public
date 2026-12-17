---
name: system-tray-silent-services
version: 1.0.0
weight: 1.5  # MEDIUM-HIGH
status: pattern
incident: illustrative
---

# System Tray for Silent Background Services

**Professional silent operation with easy access to dashboard via system tray integration**

## Problem

Console windows for background services create poor user experience:

**Problem 1: Intrusive Windows**
- Background service runs 24/7
- Console window always visible on taskbar
- Accidentally clicking closes the service
- Takes up screen real estate

**Problem 2: No Quick Access**
- User wants to check service status
- Must open browser, navigate to localhost:5001
- Dashboard URL not easily accessible
- Multiple clicks required

**Problem 3: No Easy Control**
- User wants to restart service
- Must close console window, re-run executable
- No graceful shutdown option
- No access to logs/config

**Inefficiency:**
- Console windows are intrusive for 24/7 services
- No professional user interface
- Difficult to access dashboard
- Poor user experience

**Root Cause:** Console applications (OutputType=Exe) always show windows. Need Windows GUI application with system tray integration.

## Solution: WinExe + System Tray Icon + Context Menu

**Principle:** Silent background operation with professional system tray presence

```yaml
system_tray_architecture:
  application_type:
    - OutputType: WinExe (NOT Exe)
    - TargetFramework: net9.0-windows
    - UseWindowsForms: true

  mode_detection:
    - Desktop mode: Environment.UserInteractive == true
    - Service mode: Environment.UserInteractive == false
    - Auto-detect: no manual configuration needed

  system_tray_components:
    - NotifyIcon: system tray icon with tooltip
    - ContextMenuStrip: right-click menu
    - Menu items: Dashboard, Logs, Config, Restart, Exit

  user_experience:
    - Silent: no console window
    - Accessible: double-click icon → open dashboard
    - Controllable: right-click → restart/exit
    - Professional: clean system tray integration
```

## Implementation

### 1. Project Configuration (WinExe)

**Enable Windows GUI application:**

```xml
<!-- Orchestrator.csproj -->
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net9.0-windows</TargetFramework>
    <OutputType>WinExe</OutputType>
    <UseWindowsForms>true</UseWindowsForms>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.AspNetCore.SignalR.Client" Version="9.0.0" />
  </ItemGroup>
</Project>
```

**Key properties:**
- `OutputType=WinExe` - No console window (silent)
- `TargetFramework=net9.0-windows` - Windows-specific
- `UseWindowsForms=true` - Access to NotifyIcon, ContextMenuStrip

### 2. Desktop vs Service Mode Detection

**Auto-detect execution environment:**

```csharp
// Program.cs
public class Program
{
    public static void Main(string[] args)
    {
        var builder = WebApplication.CreateBuilder(args);

        // Configure services...
        builder.Services.AddSingleton<ClickUpMonitor>();
        builder.Services.AddHostedService<OrchestrationService>();
        builder.Services.AddSignalR();

        var app = builder.Build();

        // Configure middleware...
        app.MapHub<DashboardHub>("/dashboardHub");

        // Auto-detect mode
        var isServiceMode = !Environment.UserInteractive;

        if (isServiceMode)
        {
            // Running as Windows Service
            app.Run();
        }
        else
        {
            // Running as Desktop Application
            var baseUrl = "http://localhost:5001";

            // Start web app in background
            _ = Task.Run(() => app.Run(baseUrl));

            // Show system tray icon
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            using var trayContext = new TrayApplicationContext(app, baseUrl);
            Application.Run(trayContext);
        }
    }
}
```

**Mode detection:**
- `Environment.UserInteractive == true` - Desktop mode (user logged in)
- `Environment.UserInteractive == false` - Service mode (no user session)
- Automatic: no manual configuration needed

### 3. System Tray Application Context

**Professional system tray integration:**

```csharp
public class TrayApplicationContext : ApplicationContext
{
    private readonly NotifyIcon _notifyIcon;
    private readonly WebApplication _webApp;
    private readonly string _baseUrl;

    public TrayApplicationContext(WebApplication webApp, string baseUrl)
    {
        _webApp = webApp;
        _baseUrl = baseUrl;

        // Create context menu
        var contextMenu = new ContextMenuStrip();
        contextMenu.Items.Add("Open Dashboard", null, OnOpenDashboard);
        contextMenu.Items.Add("View Logs", null, OnViewLogs);
        contextMenu.Items.Add("Open Config", null, OnOpenConfig);
        contextMenu.Items.Add(new ToolStripSeparator());
        contextMenu.Items.Add("Restart", null, OnRestart);
        contextMenu.Items.Add("Exit", null, OnExit);

        // Create system tray icon
        _notifyIcon = new NotifyIcon
        {
            Icon = SystemIcons.Application,
            Text = "Orchestrator - Autonomous Orchestration",
            Visible = true,
            ContextMenuStrip = contextMenu
        };

        // Double-click opens dashboard
        _notifyIcon.DoubleClick += OnOpenDashboard;

        // Show startup notification
        _notifyIcon.ShowBalloonTip(
            timeout: 3000,
            tipTitle: "Orchestrator Started",
            tipText: "Autonomous orchestration is running. Double-click to open dashboard.",
            icon: ToolTipIcon.Info
        );
    }

    private void OnOpenDashboard(object? sender, EventArgs e)
    {
        // Open dashboard in default browser
        Process.Start(new ProcessStartInfo
        {
            FileName = _baseUrl,
            UseShellExecute = true
        });
    }

    private void OnViewLogs(object? sender, EventArgs e)
    {
        var logPath = Path.Combine(AppContext.BaseDirectory, "logs");
        Process.Start(new ProcessStartInfo
        {
            FileName = logPath,
            UseShellExecute = true
        });
    }

    private void OnOpenConfig(object? sender, EventArgs e)
    {
        var configPath = Path.Combine(AppContext.BaseDirectory, "appsettings.json");
        Process.Start(new ProcessStartInfo
        {
            FileName = configPath,
            UseShellExecute = true
        });
    }

    private void OnRestart(object? sender, EventArgs e)
    {
        var result = MessageBox.Show(
            "Are you sure you want to restart Orchestrator?",
            "Confirm Restart",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Question
        );

        if (result == DialogResult.Yes)
        {
            // Restart application
            Process.Start(Process.GetCurrentProcess().MainModule!.FileName!);
            Application.Exit();
        }
    }

    private void OnExit(object? sender, EventArgs e)
    {
        var result = MessageBox.Show(
            "Are you sure you want to exit Orchestrator?",
            "Confirm Exit",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Warning
        );

        if (result == DialogResult.Yes)
        {
            _notifyIcon.Visible = false;
            Application.Exit();
        }
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            _notifyIcon?.Dispose();
        }
        base.Dispose(disposing);
    }
}
```

**Features:**
- **Icon:** Visible in system tray with descriptive tooltip
- **Context menu:** Right-click for 6 actions (Dashboard, Logs, Config, Separator, Restart, Exit)
- **Double-click:** Opens dashboard in default browser
- **Balloon tips:** Startup notification with auto-dismiss
- **Graceful shutdown:** Confirmation dialogs prevent accidental closure

### 4. Context Menu Actions

**Six user-accessible actions:**

| Action | Behavior | Use Case |
|--------|----------|----------|
| **Open Dashboard** | Opens http://localhost:5001 in browser | Check orchestration status, view metrics |
| **View Logs** | Opens logs folder in Explorer | Troubleshoot issues, review activity |
| **Open Config** | Opens appsettings.json in editor | Modify API keys, list IDs, settings |
| **Restart** | Confirms, then restarts application | Apply config changes, recover from errors |
| **Exit** | Confirms, then gracefully shuts down | Stop orchestration, deploy new version |

## Behavioral Tests

**Test 1: Silent Operation (No Console Window)**
```yaml
scenario: User launches Orchestrator.exe
expected_behavior: |\
  - No console window appears
  - System tray icon visible
  - Web server running (localhost:5001)
  - Orchestration service active
verification: |\
  Process.Start("Orchestrator.exe")

  # Verify no console window
  var processes = Process.GetProcessesByName("Orchestrator")
  assert processes.Length == 1
  assert processes[0].MainWindowHandle == IntPtr.Zero  # No window

  # Verify system tray icon
  # (Manual verification - check system tray for icon)

  # Verify web server
  var response = await httpClient.GetAsync("http://localhost:5001")
  assert response.IsSuccessStatusCode
failure_mode: Console window visible, intrusive, poor UX
```

**Test 2: Double-Click Opens Dashboard**
```yaml
scenario: User double-clicks system tray icon
expected_behavior: |\
  - Default browser opens
  - URL: http://localhost:5001
  - Dashboard loads successfully
verification: |\
  # Simulate double-click
  trayIcon.DoubleClick(this, EventArgs.Empty)

  # Verify browser launched
  # (Manual verification - browser opens to dashboard)
failure_mode: Nothing happens, user confused, no access to dashboard
```

**Test 3: Context Menu Actions Work**
```yaml
scenario: User right-clicks icon, selects "View Logs"
expected_behavior: |\
  - Windows Explorer opens
  - Location: app\logs folder
  - Log files visible
verification: |\
  # Simulate right-click → View Logs
  contextMenu.Items[1].Click(this, EventArgs.Empty)

  # Verify Explorer launched
  # (Manual verification - Explorer opens to logs folder)
failure_mode: Menu action doesn't work, user can't access logs
```

**Test 4: Service Mode Detection**
```yaml
scenario: Orchestrator deployed as Windows Service
expected_behavior: |\
  - Environment.UserInteractive == false
  - Service mode activated
  - No system tray icon (no user session)
  - Web server runs normally
verification: |\
  var isServiceMode = !Environment.UserInteractive
  assert isServiceMode == true

  # Service mode: no tray icon, just web server
  assert trayIcon == null
  assert webApp.IsRunning == true
failure_mode: Service crashes, tries to create tray icon with no desktop
```

## Examples

### Example 1: Desktop Mode (System Tray)

**User experience:**
```
1. User double-clicks Orchestrator.exe
2. No window appears (silent)
3. System tray icon appears with tooltip "Orchestrator - Autonomous Orchestration"
4. Balloon notification: "Orchestrator Started - Double-click to open dashboard"
5. Orchestration runs silently in background
6. User double-clicks icon → Browser opens to dashboard
7. User sees real-time metrics, agent activity
8. User right-clicks icon → "Exit" → Confirmation → Service stops
```

### Example 2: Service Mode (No Tray)

**Deployment scenario:**
```
1. Administrator installs Orchestrator as Windows Service
2. Service starts automatically at boot
3. No user logged in (no desktop session)
4. Environment.UserInteractive == false detected
5. Service mode activated
6. Web server runs on localhost:5001
7. No system tray icon (no user to see it)
8. SignalR dashboard accessible via browser
9. Service runs 24/7 unattended
```

### Example 3: Context Menu Usage

**Power user workflow:**
```
Right-click system tray icon:

┌─────────────────────────┐
│ Open Dashboard          │ ← Click → Browser to localhost:5001
│ View Logs               │ ← Click → Explorer to logs/
│ Open Config             │ ← Click → Notepad with appsettings.json
├─────────────────────────┤
│ Restart                 │ ← Click → Confirm → App restarts
│ Exit                    │ ← Click → Confirm → App closes
└─────────────────────────┘
```

## Integration

**When to Use System Tray:**

```yaml
# Use system tray when:
use_cases:
  - Background services running 24/7
  - Desktop applications needing silent operation
  - Need easy access to dashboard/logs/config
  - Professional user experience required
  - Windows platform

# Don't use when:
avoid_cases:
  - Console output is primary interface
  - Cross-platform requirement (Linux/Mac don't have system tray)
  - Service-only deployment (no desktop users)
  - Temporary/short-lived processes
```

**Configuration:**

```yaml
system_tray_config:
  project:
    output_type: WinExe
    target_framework: net9.0-windows
    use_windows_forms: true

  icon:
    source: SystemIcons.Application (default) OR custom .ico file
    tooltip: "[AppName] - [Description]"

  context_menu:
    items:
      - Open Dashboard (double-click also)
      - View Logs
      - Open Config
      - Separator
      - Restart
      - Exit

  notifications:
    startup_balloon: true
    timeout_seconds: 3
```

**Success Criteria:**

```yaml
# System tray integration is successful when:
success_criteria:
  - No console window visible
  - System tray icon appears with tooltip
  - Double-click opens dashboard
  - Right-click shows context menu with all actions
  - Actions work correctly (Dashboard, Logs, Config, Restart, Exit)
  - Graceful shutdown with confirmation
  - Service mode works without tray (Environment.UserInteractive detection)
```

## Version History

**v1.0.0** - Initial public release
- System tray for silent background services pattern
- WinExe + NotifyIcon + ContextMenuStrip implementation
- Desktop mode (system tray) + Service mode (no tray) auto-detection
- Six context menu actions (Dashboard, Logs, Config, Restart, Exit)
- Key innovation: Environment.UserInteractive for mode detection
- Behavioral change: intrusive console → professional system tray
- Status: pattern
