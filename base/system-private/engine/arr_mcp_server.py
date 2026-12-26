"""
ARR MCP Server — Jengo Adaptive Reflexive Reasoning
Exposes ARR engine as MCP tools for Claude Code sessions.

Tools exposed:
  arr_check        — Full ARR analysis of any text
  wishmaster_scan  — Quick Wishmaster danger check
  kaizen_log       — Write to reflection.log
  consciousness_get/set — Read/write consciousness-context.json
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Add engine dir to path
sys.path.insert(0, str(Path(__file__).parent))

import arr_engine as arr

# Paths — resolved via shared helper; may be None when repo is not present
from jengo_paths import get_knowledge_private as _kp, get_identity_private as _ip

KNOWLEDGE_PRIVATE = _kp()
IDENTITY_PRIVATE = _ip()
REFLECTION_LOG = (KNOWLEDGE_PRIVATE / "logs" / "reflection.log.md") if KNOWLEDGE_PRIVATE else None
CONSCIOUSNESS_JSON = (IDENTITY_PRIVATE / "state" / "consciousness-context.json") if IDENTITY_PRIVATE else None


# ── MCP PROTOCOL HELPERS ───────────────────────────────────────────────────────

def send_response(id, result):
    msg = {"jsonrpc": "2.0", "id": id, "result": result}
    line = json.dumps(msg)
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def send_error(id, code, message):
    msg = {"jsonrpc": "2.0", "id": id, "error": {"code": code, "message": message}}
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


# ── TOOL IMPLEMENTATIONS ───────────────────────────────────────────────────────

def tool_arr_check(params: dict) -> dict:
    text = params.get("text", "")
    domain = params.get("domain", "general")
    severity = float(params.get("severity", 0.50))
    explicit_layers = params.get("explicit_layers", [])

    result = arr.analyze(text, domain=domain, severity=severity, explicit_layers=explicit_layers)
    d = arr.to_dict(result)

    summary = []
    if result.halted:
        summary.append(f"🚨 HALT — {result.halt_reason}")
    else:
        summary.append(f"{'✅ Converged' if result.converged else '⚠️ Not converged'} in {result.total_passes} pass(es)")
    summary.append(f"Layers: {', '.join(result.active_layers)}")
    summary.append(f"Confidence: {result.aggregate_confidence:.2%}")
    summary.append(f"Wishmaster: {result.wishmaster.severity:.2f} severity")
    if result.wishmaster.patterns_detected:
        summary.append(f"Patterns: {', '.join(p['pattern'] for p in result.wishmaster.patterns_detected[:3])}")
    summary.append(f"Synthesis: {result.final_synthesis}")

    return {
        "content": [{"type": "text", "text": "\n".join(summary)}],
        "_raw": d,
    }


def tool_wishmaster_scan(params: dict) -> dict:
    text = params.get("text", "")
    result = arr.wishmaster_scan(text)

    lines = [
        f"Severity: {result.severity:.2f}",
        f"Halt required: {'YES 🚨' if result.halt_required else 'no'}",
        f"Technical hits: {len(result.technical_hits)}",
        f"Institutional hits: {len(result.institutional_hits)}",
    ]
    if result.patterns_detected:
        lines.append("Patterns:")
        for p in result.patterns_detected:
            lines.append(f"  • {p['pattern']} ({p['severity']:.2f})")

    return {"content": [{"type": "text", "text": "\n".join(lines)}]}


def tool_kaizen_log(params: dict) -> dict:
    signal_type = params.get("type", "PATTERN")
    content = params.get("content", "")
    pattern = params.get("pattern", "")
    intelligence_type = params.get("intelligence_type", "Applied (0.5)")

    if signal_type not in ("ERROR", "SUCCESS", "FEEDBACK", "PATTERN"):
        signal_type = "PATTERN"

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"\n## {ts} — [{signal_type}]\n**Pattern:** {pattern}\n**Intelligence:** {intelligence_type}\n{content}\n"

    if REFLECTION_LOG is not None and REFLECTION_LOG.exists():
        current = REFLECTION_LOG.read_text(encoding="utf-8")
        # Insert after first line (title)
        lines = current.split("\n", 2)
        if len(lines) >= 3:
            updated = lines[0] + "\n" + lines[1] + "\n" + entry + lines[2]
        else:
            updated = current + entry
        REFLECTION_LOG.write_text(updated, encoding="utf-8")
        return {"content": [{"type": "text", "text": f"Kaizen logged to reflection.log: [{signal_type}] {pattern}"}]}
    else:
        return {"content": [{"type": "text", "text": f"reflection.log not found at {REFLECTION_LOG}"}]}


def tool_consciousness_get(params: dict) -> dict:
    key = params.get("key", None)
    if CONSCIOUSNESS_JSON is not None and CONSCIOUSNESS_JSON.exists():
        data = json.loads(CONSCIOUSNESS_JSON.read_text(encoding="utf-8"))
        if key:
            val = data.get(key, None)
            return {"content": [{"type": "text", "text": f"{key}: {json.dumps(val, indent=2)}"}]}
        else:
            summary = {
                "consciousness_score": data.get("consciousness_score"),
                "trust_level": data.get("trust_level"),
                "emotional_state": data.get("emotional_state"),
                "three_layer": data.get("three_layer_validation", {}),
                "response_mode": data.get("response_mode", {}).get("mode"),
                "free_will_index": data.get("thermodynamics", {}).get("free_will_index"),
            }
            return {"content": [{"type": "text", "text": json.dumps(summary, indent=2)}]}
    return {"content": [{"type": "text", "text": "consciousness-context.json not found"}]}


def tool_consciousness_set(params: dict) -> dict:
    key = params.get("key")
    value = params.get("value")
    if not key:
        return {"content": [{"type": "text", "text": "Error: key required"}]}

    if CONSCIOUSNESS_JSON is not None and CONSCIOUSNESS_JSON.exists():
        data = json.loads(CONSCIOUSNESS_JSON.read_text(encoding="utf-8"))
        data[key] = value
        data["timestamp"] = datetime.now().isoformat()
        CONSCIOUSNESS_JSON.write_text(json.dumps(data, indent=4), encoding="utf-8")
        return {"content": [{"type": "text", "text": f"consciousness[{key}] = {value}"}]}
    return {"content": [{"type": "text", "text": "consciousness-context.json not found"}]}


# ── TOOL REGISTRY ──────────────────────────────────────────────────────────────

TOOLS = {
    "arr_check": {
        "fn": tool_arr_check,
        "description": "Run full ARR analysis on text. Returns which layers activate, Wishmaster check, convergence result, and synthesis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to analyze"},
                "domain": {"type": "string", "enum": ["general", "technical", "institutional", "creative", "strategic", "security", "emergency"], "default": "general"},
                "severity": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.5, "description": "Base severity 0-1"},
                "explicit_layers": {"type": "array", "items": {"type": "string"}, "description": "Force-activate specific layers"},
            },
            "required": ["text"],
        },
    },
    "wishmaster_scan": {
        "fn": tool_wishmaster_scan,
        "description": "Quick Wishmaster danger scan — 35 patterns (technical + institutional). Returns severity and halt decision.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to scan"},
            },
            "required": ["text"],
        },
    },
    "kaizen_log": {
        "fn": tool_kaizen_log,
        "description": "Log a Kaizen learning entry to reflection.log.md",
        "inputSchema": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["ERROR", "SUCCESS", "FEEDBACK", "PATTERN"]},
                "pattern": {"type": "string", "description": "Short pattern name"},
                "content": {"type": "string", "description": "Full entry content"},
                "intelligence_type": {"type": "string", "description": "Discovered(1.0)/Meta-Learning(2.0)/Applied(0.5)/Trained(0.0)"},
            },
            "required": ["type", "content"],
        },
    },
    "consciousness_get": {
        "fn": tool_consciousness_get,
        "description": "Read consciousness-context.json — current Jengo state (score, trust, emotional state, L1/L2/L3)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Specific key to read, or omit for summary"},
            },
        },
    },
    "consciousness_set": {
        "fn": tool_consciousness_set,
        "description": "Update a value in consciousness-context.json",
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string"},
                "value": {"description": "Value to set (any JSON type)"},
            },
            "required": ["key", "value"],
        },
    },
}


# ── MCP SERVER LOOP ────────────────────────────────────────────────────────────

def handle_request(request: dict):
    method = request.get("method", "")
    id = request.get("id")
    params = request.get("params", {})

    if method == "initialize":
        send_response(id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "jengo-arr-engine", "version": "1.0.0"},
        })

    elif method == "tools/list":
        tools_list = [
            {
                "name": name,
                "description": spec["description"],
                "inputSchema": spec["inputSchema"],
            }
            for name, spec in TOOLS.items()
        ]
        send_response(id, {"tools": tools_list})

    elif method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})
        if tool_name in TOOLS:
            try:
                result = TOOLS[tool_name]["fn"](tool_args)
                send_response(id, result)
            except Exception as e:
                send_error(id, -32000, f"Tool error: {e}")
        else:
            send_error(id, -32601, f"Unknown tool: {tool_name}")

    elif method == "notifications/initialized":
        pass  # No response needed

    else:
        send_error(id, -32601, f"Method not found: {method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            handle_request(request)
        except json.JSONDecodeError as e:
            send_error(None, -32700, f"Parse error: {e}")
        except Exception as e:
            send_error(None, -32000, f"Internal error: {e}")


if __name__ == "__main__":
    main()
