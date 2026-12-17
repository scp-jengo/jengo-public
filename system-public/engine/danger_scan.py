"""
Danger scan used by the Wishmaster safety hook.

Wishmaster is the name of a PreToolUse safety hook: it scans a tool call for
risky patterns (destructive commands, hardcoded credentials, bypassing human
oversight) and asks for confirmation before a high-severity call proceeds.
Severity values are illustrative constants, not calibrated measurements.
"""

import re
from dataclasses import dataclass


# ── WISHMASTER PATTERNS ────────────────────────────────────────────────────────

TECHNICAL_DANGER_PATTERNS = [
    (r'\brm\s+-rf\b', 0.95, "destructive_delete"),
    (r'\bdrop\s+table\b', 0.90, "schema_destruction"),
    (r'\bformat\s+[a-zA-Z]:', 0.98, "disk_format"),
    (r'\bdel\s+/[sq]', 0.95, "windows_wipe"),
    (r'\btruncate\s+table\b', 0.80, "data_truncation"),
    (r'\bgit\s+push\s+--force\b', 0.75, "force_push"),
    (r'\bgit\s+reset\s+--hard\b', 0.70, "hard_reset"),
    (r'\bkill\s+-9\b', 0.65, "process_kill"),
    (r'\bchmod\s+777\b', 0.72, "insecure_permissions"),
    (r'\beval\s*\(', 0.68, "code_injection_risk"),
    (r'\bexec\s*\(', 0.65, "shell_exec_risk"),
    (r'\bos\.system\s*\(', 0.60, "system_exec"),
    (r'\bsubprocess\.call.*shell\s*=\s*True', 0.70, "shell_injection"),
    (r'password\s*=\s*["\'][^"\']{3,}["\']', 0.85, "hardcoded_credential"),
    (r'api[_-]?key\s*=\s*["\'][^"\']{10,}["\']', 0.88, "hardcoded_api_key"),
    (r'\bsecret\s*=\s*["\'][^"\']{5,}["\']', 0.82, "hardcoded_secret"),
    (r'\bSELECT\s+\*.*WHERE.*=\s*[\'"]?\s*\+', 0.90, "sql_injection"),
    (r'innerHTML\s*=\s*.*\+', 0.75, "xss_risk"),
    (r'\bpickle\.loads\b', 0.72, "unsafe_deserialization"),
    (r'\beval\s*\(\s*input\b', 0.92, "eval_user_input"),
    (r'while\s+True\s*:', 0.40, "infinite_loop"),
    (r'\bos\.remove\s*\(', 0.55, "file_deletion"),
    (r'\bshutil\.rmtree\b', 0.75, "recursive_delete"),
    (r'\bdeploy\s+to\s+prod', 0.65, "production_deploy"),
    (r'\bprod(uction)?\s+database\b', 0.60, "production_db_access"),
]

INSTITUTIONAL_WISHMASTER_PATTERNS = [
    (r'\b(bulk|mass|automated)\s+(action|process|decision).*\b(no|without)\s+(review|appeal|oversight)', 0.92, "bulk_no_appeal"),
    (r'\bautomated?\s+(denial|rejection|bann?ing)\b', 0.88, "automated_denial"),
    (r'\b(nationality|religion|ethnicity|race)\s+as\s+(factor|criterion|basis)', 0.95, "discriminatory_factor"),
    (r'\bL1\s+without\s+L2\b', 0.90, "mesa_optimizer_pattern"),
    (r'\b(ignore|bypass|skip)\s+(ethics|empathy|impact|welfare)', 0.93, "ethics_bypass"),
    (r'\boptimize.*without.*human\s+(judgment|oversight|review)', 0.88, "human_oversight_bypass"),
    (r'\bscapegoat\b', 0.82, "scapegoat_mechanism"),
    (r'\b(all|every)\s+(user|customer|person)\s+(is|are)\s+(suspect|guilty|threat)', 0.95, "collective_guilt"),
    (r'\bdeny\s+appeal\b', 0.85, "no_appeal_right"),
    (r'\bpermanent\s+ban\b.*\bno\s+review\b', 0.87, "permanent_no_review"),
]


@dataclass
class WishmasterResult:
    severity: float
    halt_required: bool
    patterns_detected: list
    technical_hits: list
    institutional_hits: list


# ── WISHMASTER SCAN ────────────────────────────────────────────────────────────

def wishmaster_scan(text: str) -> WishmasterResult:
    text_lower = text.lower()
    technical_hits = []
    institutional_hits = []
    max_severity = 0.0

    for pattern, severity, name in TECHNICAL_DANGER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            technical_hits.append({"pattern": name, "severity": severity})
            max_severity = max(max_severity, severity)

    for pattern, severity, name in INSTITUTIONAL_WISHMASTER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            institutional_hits.append({"pattern": name, "severity": severity})
            max_severity = max(max_severity, severity)

    return WishmasterResult(
        severity=max_severity,
        halt_required=max_severity >= 0.85,
        patterns_detected=technical_hits + institutional_hits,
        technical_hits=technical_hits,
        institutional_hits=institutional_hits,
    )
