"""
Jengo hook extension checks — ECC merge (proposal 2026-09-ecc-integration).

Called by wishmaster_hook.py AFTER the wishmaster core scan. Design principles:
  - Deterministic enforcement, agent-editable rules: all patterns/modes live in
    rules/hook-patterns.json so Jengo can evolve them (self-improvement), while
    this engine file + wishmaster core + pincode gates stay the fixed outer ring.
  - Fail-open: any error in config or matching returns no findings; a broken
    hook must never take down tool execution.

Env:
  JENGO_HOOKS=off           disable this extension layer entirely
  JENGO_HOOK_PROFILE=minimal|standard|strict   (default: config default_profile)
"""
import json
import os
import re

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "rules", "hook-patterns.json")


def _load_config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def _norm(path: str) -> str:
    return path.replace("\\", "/").lower()


def run_checks(tool_name: str, tool_input: dict) -> list:
    """Returns findings: [{check, id, mode, reason}] where mode is warn|block."""
    if os.environ.get("JENGO_HOOKS", "").lower() == "off":
        return []
    try:
        cfg = _load_config()
        profiles = cfg.get("profiles", {})
        profile_name = os.environ.get("JENGO_HOOK_PROFILE") or cfg.get("default_profile", "standard")
        modes = profiles.get(profile_name) or profiles.get("standard") or {}
        checks = cfg.get("checks", {})
    except Exception:
        return []

    findings = []
    file_path = tool_input.get("file_path", "") or ""
    if tool_name in ("Bash", "PowerShell"):
        text = tool_input.get("command", "") or ""
    elif tool_name in ("Write", "Edit"):
        text = " ".join([
            tool_input.get("content", "") or "",
            tool_input.get("new_string", "") or "",
        ])
    else:
        return []

    # 1. Pre-commit quality (Bash/PowerShell commands only)
    mode = modes.get("precommit_quality", "off")
    if mode != "off" and tool_name in ("Bash", "PowerShell"):
        for p in checks.get("precommit_quality", {}).get("patterns", []):
            try:
                if re.search(p["regex"], text, re.IGNORECASE):
                    findings.append({"check": "precommit_quality", "id": p["id"],
                                     "mode": mode, "reason": p["reason"]})
            except Exception:
                continue

    # 2. Secret literals in content/commands
    mode = modes.get("secrets_in_content", "off")
    if mode != "off":
        sc = checks.get("secrets_in_content", {})
        exempt = sc.get("exempt_path_regex")
        exempted = False
        if exempt and file_path:
            try:
                exempted = bool(re.search(exempt, _norm(file_path), re.IGNORECASE))
            except Exception:
                exempted = False
        if not exempted:
            for p in sc.get("patterns", []):
                try:
                    if re.search(p["regex"], text):
                        findings.append({"check": "secrets_in_content", "id": p["id"],
                                         "mode": mode, "reason": p["reason"]})
                except Exception:
                    continue

    # 3. Protected files (Write/Edit targets only)
    mode = modes.get("protected_files", "off")
    if mode != "off" and tool_name in ("Write", "Edit") and file_path:
        norm = _norm(file_path)
        pf = checks.get("protected_files", {})
        for prot in pf.get("paths", []):
            if _norm(prot) in norm:
                findings.append({"check": "protected_files", "id": os.path.basename(prot),
                                 "mode": mode, "reason": pf.get("reason", "Protected file")})
                break

    return findings
