#!/usr/bin/env python3
"""A2A proxy with OpenCode CLI integration"""
import subprocess, json, os, uuid
from flask import Flask, request, jsonify
from datetime import datetime
app = Flask(__name__)

def call_opencode_cli(message, cwd=None):
    cmd = [r"C:\Users\Kirill\.opencode\bin\opencode.exe", "run", message, "--agent", "general", "--format", "json"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=cwd)
        if result.returncode == 0:
            return result.stdout[:2000]
        return f"Error: {result.stderr[:500]}"
    except Exception as e:
        return f"Exception: {str(e)}"

@app.route('/.well-known/agent.json')
def agent_card():
    return jsonify({
        "name": "opencode-a2a-integrated",
        "description": "OpenCode with real CLI integration",
        "url": "http://localhost:8086",
        "version": "1.0.0",
        "capabilities": {"streaming": False, "pushNotifications": False, "stateTransitionHistory": True},
        "skills": [{"id": "opencode/code", "name": "Code Execution", "tags": ["code"]}]
    })

@app.route('/a2a', methods=['POST'])
def handle():
    data = request.json
    if data.get('method') == 'tasks/send':
        params = data.get('params', {})
        msg_parts = params.get('message', {}).get('parts', [])
        text = ' '.join([p.get('text', '') for p in msg_parts if p.get('type') == 'text'])
        
        print(f"[A2A] Task: {text[:80]}...")
        result = call_opencode_cli(text)
        
        return jsonify({
            "jsonrpc": "2.0",
            "id": data.get('id'),
            "result": {
                "id": params.get('id', str(uuid.uuid4())),
                "status": {"state": "completed", "timestamp": datetime.utcnow().isoformat()},
                "artifacts": [{"name": "result", "parts": [{"type": "text", "text": result}]}]
            }
        })
    return jsonify({"error": {"code": -32601, "message": "Method not found"}})

if __name__ == '__main__':
    print("[A2A] OpenCode Integrated Server: http://localhost:8086")
    app.run(host='localhost', port=8086, debug=False, threaded=True)
