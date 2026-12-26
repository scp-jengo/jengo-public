"""Test helper: emulation of the TaskManager human-input gate (JengoWork task 5426).

Mirrors TaskManager.Api/Services/VerifyGateService.cs (IsValidInputSummary + CheckHumanInputSummary): an AGENT
moving a task INTO a human-input lane may only do so when its NEWEST comment on the task starts - first non-blank
line - with the literal prefix followed by one non-empty sentence of at most 120 characters. Otherwise the server
answers HTTP 422 with a body like {"gate": "input_summary", "missing": ["input_summary"], "taskId": N}.

The prefix and the limit are written out here on purpose (not imported from task_imagery): the tests must fail if the
tool's own constants drift away from what the server enforces.
"""
from __future__ import annotations

PREFIX = "**What I need from you:**"
MAX_CHARS = 120
HUMAN_INPUT_STATUSES = ("needs input", "blocked", "feedback")


def is_valid_input_summary(text: str | None) -> bool:
    if not text or not text.strip():
        return False
    first_line = text.lstrip().split("\n")[0].rstrip()
    if not first_line.startswith(PREFIX):
        return False
    summary = first_line[len(PREFIX):].strip()
    return 0 < len(summary) <= MAX_CHARS


def violation(to_status: str, newest_agent_comment: str | None, task_id: int | str) -> dict | None:
    """None = the move is allowed; otherwise the 422 body the server would send."""
    if to_status.lower() not in HUMAN_INPUT_STATUSES or is_valid_input_summary(newest_agent_comment):
        return None
    return {"gate": "input_summary", "missing": ["input_summary"], "taskId": task_id,
            "message": f"your newest comment must lead with '{PREFIX} <one actionable sentence, max {MAX_CHARS} chars>'"}
