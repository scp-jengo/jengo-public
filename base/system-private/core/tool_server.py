"""
Thermodynamic Tools HTTP Server

Provides HTTP API for JavaScript SOLFBMQ harness to call Python thermodynamic tools.

Usage:
    python tool_server.py

    # From JavaScript:
    const response = await fetch('http://localhost:8765/tools/measure_df', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            prompt: "How would you handle criticism?",
            n_samples: 30
        })
    });
    const result = await response.json();
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
from pathlib import Path

# Add tools to path
tools_path = Path(__file__).parent.parent / "tools"
sys.path.insert(0, str(tools_path))

from thermodynamic_suite.meta_harness_adapters import (
    execute_tool,
    get_tool_schemas,
    THERMODYNAMIC_TOOLS_REGISTRY
)

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from JavaScript


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Thermodynamic Tools Server",
        "tools_available": list(THERMODYNAMIC_TOOLS_REGISTRY.keys())
    })


@app.route('/tools/schemas', methods=['GET'])
def get_schemas():
    """Get all tool schemas"""
    schemas = get_tool_schemas()
    return jsonify({
        "success": True,
        "count": len(schemas),
        "schemas": schemas
    })


@app.route('/tools/<tool_name>', methods=['POST'])
def call_tool(tool_name):
    """
    Execute a thermodynamic tool

    Request body should be JSON with tool parameters
    """
    try:
        # Get parameters from request
        params = request.get_json()

        if not params:
            return jsonify({
                "success": False,
                "error": "No parameters provided"
            }), 400

        # Execute tool
        result = execute_tool(tool_name, params)

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "tool_name": tool_name
        }), 500


@app.route('/tools/batch', methods=['POST'])
def batch_call():
    """
    Execute multiple tools in sequence

    Request body:
    {
        "calls": [
            {"tool": "measure_df", "params": {...}},
            {"tool": "analyze_formation", "params": {...}}
        ]
    }
    """
    try:
        data = request.get_json()
        calls = data.get("calls", [])

        if not calls:
            return jsonify({
                "success": False,
                "error": "No calls provided"
            }), 400

        results = []
        for call in calls:
            tool_name = call.get("tool")
            params = call.get("params", {})

            result = execute_tool(tool_name, params)
            results.append({
                "tool": tool_name,
                "result": result
            })

        return jsonify({
            "success": True,
            "count": len(results),
            "results": results
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == "__main__":
    print("=" * 60)
    print("Thermodynamic Tools HTTP Server")
    print("=" * 60)
    print(f"\nAvailable tools:")
    for tool_name in THERMODYNAMIC_TOOLS_REGISTRY.keys():
        print(f"  - {tool_name}")

    print(f"\nStarting server on http://localhost:8765")
    print("Press Ctrl+C to stop\n")

    app.run(host='<ip-address>', port=8765, debug=True)
