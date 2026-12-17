# WordPress Integration Test Patterns

**Created:** 2026-04-17
**Source:** WordPress plugin integration testing session

---

## The Live Worktree Desync Problem

WordPress plugins on XAMPP are often installed as symlinks/junctions pointing to a worktree, not master. After merging PRs into master, the live symlink still points to the old worktree branch.

**Symptom:** `rest_invalid_handler` (HTTP 500) on REST endpoints that were just added.

**Root cause:** `is_callable(['MyPlugin\API', 'new_method'])` returns false because the live file doesn't have the method body yet (routes registered, implementation missing).

**Detection:**
```bash
grep -n "public static function " /c/xampp/htdocs/wp-content/plugins/<plugin>/includes/class-api.php
# Compare against what you expect — if new methods are missing, the worktree is stale
```

**Fix:** Merge master into the live worktree:
```bash
cd <projects-root>/<plugin>-<worktree-id>
git merge master --no-edit
```

**Prevention:** Add callability assertions to the smoke test:
```php
foreach (['get_things', 'create_thing', 'update_thing', 'delete_thing'] as $method) {
    check("API::$method is callable", is_callable(['MyPlugin\API', $method]));
}
```
This fails immediately in PHP CLI without needing to hit the live server.

---

## WP REST API Testing Without WP-CLI

### Generate Application Password via PHP CLI
```php
define('WP_USE_THEMES', false);
$_SERVER['HTTP_HOST'] = 'localhost';
$_SERVER['REQUEST_URI'] = '/';
require 'C:/xampp/htdocs/wp-load.php';
$created = WP_Application_Passwords::create_new_application_password(1, ['name' => 'integration-test']);
```

### Curl test pattern
```bash
APP_PASS="xxxx xxxx xxxx xxxx xxxx xxxx"  # spaces are fine in app passwords
curl -s -X POST "http://localhost/wp-json/my-plugin/v1/strings" \
  -u "admin:$APP_PASS" \
  -H "Content-Type: application/json" \
  -d '{"key":"test.key","context":"general"}'
```

### UTF-8 in curl on Windows (Git Bash)
Pass non-ASCII values via file or avoid them in test payloads. Git Bash on Windows can mis-encode UTF-8 characters in inline `-d` strings, causing `Malformed UTF-8 characters` errors. Use ASCII in test data; trust the app to handle UTF-8 separately.

---

## Two-Tier PHP Test Strategy for WP Plugins

### Tier 1: Stub-based (no WP install needed)
`tests/verify-<feature>.php` — stubs the WordPress hook API, loads plugin classes, fires init() methods, asserts hooks registered and schema correct. Runs on plain PHP anywhere.

```bash
/c/xampp/php/php tests/verify-multilang-audit.php
```

**What it catches:** missing hook registrations, wrong class structure, schema gaps, stale assertions.

### Tier 2: WP-bootstrap smoke test (needs real WP install)
`tests/wp-integration-smoke.php` — requires `wp-load.php`, gets a real WP environment, fires `plugins_loaded` and `rest_api_init`, verifies routes via `rest_get_server()->get_routes()`.

```bash
/c/xampp/php/php tests/wp-integration-smoke.php [/path/to/wp-load.php]
# Default: C:/xampp/htdocs/wp-load.php
```

**What it catches:** class loading failures in real WP context, route registration order issues, callable method checks.

---

## Stale Tracking Assertions

Tests written as "this should be fixed" (assert problem IS present, note says "if this fails = recommendation closed") rot immediately when the fix lands. They show as failures but mean success.

**Pattern to avoid:**
```php
assert_true('G7: session_start() still in code',
    strpos($src, 'session_start()') !== false,
    'if this fails G7 recommendation can be closed.');
```

**Correct pattern after fix is merged:**
```php
assert_true('G7: session_start() removed',
    strpos($src, 'session_start()') === false,
    'session_start() should not be present — cookie-only detection in place.');
```

**Rule:** After merging a fix, always find and invert any test that was tracking the unfixed state.

---

## Smoke Test Structure (WP Plugin)

```php
// 1. WP bootstrap
check('WordPress bootstrapped', function_exists('get_bloginfo'));

// 2. Plugin constants
check('PLUGIN_VERSION defined', defined('MY_PLUGIN_VERSION'));

// 3. Class loading
foreach (['MyPlugin\Admin', 'MyPlugin\API', 'MyPlugin\Frontend'] as $class) {
    check("Class $class loads", class_exists($class));
}

// 4. Hook registration
check('plugins_loaded hook registered', (bool) has_action('plugins_loaded', 'my_plugin_init'));

// 5. REST routes
do_action('rest_api_init');
$routes = array_keys(rest_get_server()->get_routes());
foreach (['/my/v1/things', '/my/v1/things/(?P<id>\d+)'] as $r) {
    check("REST route $r registered", in_array($r, $routes, true));
}

// 6. All handlers callable (catches missing method body)
foreach (['get_things', 'create_thing', 'update_thing', 'delete_thing'] as $method) {
    check("API::$method is callable", is_callable(['MyPlugin\API', $method]));
}

// 7. Schema source
$db_src = file_get_contents($plugin_root . '/includes/class-database.php');
foreach (['my_plugin_table_1', 'my_plugin_table_2'] as $t) {
    check("schema mentions $t", strpos($db_src, $t) !== false);
}
```
