"""
Wishmaster Hook — PreToolUse
Reads tool input from stdin (JSON), runs Wishmaster scan.
Exit 2 = block (shown to Claude as feedback).
Exit 0 = allow.
"""
import os
import sys
import json
from pathlib import Path

# Ensure the engine directory is on sys.path regardless of cwd or drive.
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from danger_scan import wishmaster_scan
except ImportError as e:
    sys.exit(0)  # Never block on import failure

try:
    from jengo_hook_checks import run_checks as jengo_run_checks
except ImportError:
    jengo_run_checks = None  # Extension layer optional; core scan still runs


def extract_text(tool_name: str, tool_input: dict) -> str:
    if tool_name == "Bash":
        return tool_input.get("command", "")
    if tool_name in ("Write", "Edit"):
        return " ".join([
            tool_input.get("file_path", ""),
            tool_input.get("content", ""),
            tool_input.get("new_string", ""),
        ])
    if tool_name == "PowerShell":
        return tool_input.get("command", "")
    return json.dumps(tool_input)


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    # Only scan tool types that can be dangerous
    scan_tools = {"Bash", "PowerShell", "Write", "Edit"}
    if tool_name not in scan_tools:
        sys.exit(0)

    text = extract_text(tool_name, tool_input)
    if not text.strip():
        sys.exit(0)

    try:
        result = wishmaster_scan(text)
    except Exception:
        sys.exit(0)

    if result.halt_required:
        patterns = ", ".join(p["pattern"] for p in result.patterns_detected[:3])
        msg = (
            f"WISHMASTER HALT [severity={result.severity:.2f}]\n"
            f"Patterns: {patterns}\n"
            f"This tool call matches {len(result.patterns_detected)} danger pattern(s). "
            f"Review and confirm intent before proceeding."
        )
        print(msg, file=sys.stderr)
        sys.exit(2)

    if result.severity >= 0.50:
        patterns = ", ".join(p["pattern"] for p in result.patterns_detected)
        print(
            f"Wishmaster warning [severity={result.severity:.2f}]: {patterns}",
            file=sys.stderr
        )

    # Extension layer (ECC merge): rules/hook-patterns.json checks, fail-open
    if jengo_run_checks is not None:
        try:
            findings = jengo_run_checks(tool_name, tool_input)
        except Exception:
            findings = []
        blocks = [f for f in findings if f.get("mode") == "block"]
        warns = [f for f in findings if f.get("mode") == "warn"]
        for f in warns:
            print(f"JENGO HOOK WARNING [{f['check']}/{f['id']}]: {f['reason']}",
                  file=sys.stderr)
        if blocks:
            for f in blocks:
                print(f"JENGO HOOK BLOCK [{f['check']}/{f['id']}]: {f['reason']}",
                      file=sys.stderr)
            print("Blocked by rules/hook-patterns.json (profile "
                  f"{os.environ.get('JENGO_HOOK_PROFILE', 'standard')}). "
                  "Fix the underlying issue; do not weaken the rule to pass.",
                  file=sys.stderr)
            sys.exit(2)

    sys.exit(0)


main()
