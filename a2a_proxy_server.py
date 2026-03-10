#!/usr/bin/env python3
"""
A2A Proxy Server for OpenCode
Exposes A2A protocol endpoints and translates to OpenCode HTTP API
"""

from flask import Flask, request, jsonify
import requests
import uuid
from datetime import datetime
import json

app = Flask(__name__)
OPENCODE_URL = "http://localhost:8082"

def create_agent_card():
    """Create agent card for OpenCode A2A proxy"""
    return {
        "name": "opencode-a2a-proxy",
        "description": "A2A proxy for OpenCode coding agent",
        "url": "http://localhost:8086",
        "version": "1.0.0", 
        "capabilities": {
            "streaming": False,
            "pushNotifications": False,
            "stateTransitionHistory": True
        },
        "skills": [
            {
                "id": "opencode/code-writing",
                "name": "Code Writing",
                "description": "Write code based on requirements",
                "tags": ["code", "python", "javascript"]
            },
            {
                "id": "opencode/code-review", 
                "name": "Code Review",
                "description": "Review and improve code",
                "tags": ["review", "refactor"]
            }
        ]
    }

@app.route('/.well-known/agent.json')
def get_agent_card():
    """Return agent capability card"""
    return jsonify(create_agent_card())

@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        "name": "A2A Proxy for OpenCode",
        "version": "1.0.0",
        "endpoints": [
            "GET /.well-known/agent.json",
            "POST /a2a"
        ]
    })

@app.route('/a2a', methods=['POST'])
def handle_a2a():
    """Handle A2A JSON-RPC requests"""
    data = request.json
    method = data.get('method')
    
    if method == 'tasks/send':
        return handle_task_send(data)
    elif method == 'tasks/get':
        return handle_task_get(data)
    else:
        return jsonify({
            "jsonrpc": "2.0",
            "id": data.get('id'),
            "error": {"code": -32601, "message": f"Method {method} not found"}
        })

def handle_task_send(data):
    """Handle tasks/send method"""
    params = data.get('params', {})
    task_id = params.get('id', str(uuid.uuid4()))
    message = params.get('message', {})
    
    # Extract text from message parts
    parts = message.get('parts', [])
    text_parts = [p.get('text', '') for p in parts if p.get('type') == 'text']
    user_message = ' '.join(text_parts)
    
    print(f"[A2A] Task received: {task_id}")
    print(f"[A2A] Message: {user_message[:100]}...")
    
    # Delegate to OpenCode via HTTP or execute directly
    # For now, return a mock response since OpenCode doesn't expose direct API
    result = execute_task_locally(user_message)
    
    return jsonify({
        "jsonrpc": "2.0",
        "id": data.get('id'),
        "result": {
            "id": task_id,
            "status": {
                "state": "completed",
                "timestamp": datetime.utcnow().isoformat()
            },
            "artifacts": [
                {
                    "name": "result",
                    "parts": [{"type": "text", "text": result}]
                }
            ]
        }
    })

def handle_task_get(data):
    """Handle tasks/get method"""
    params = data.get('params', {})
    task_id = params.get('id')
    
    return jsonify({
        "jsonrpc": "2.0",
        "id": data.get('id'),
        "result": {
            "id": task_id,
            "status": {
                "state": "completed",
                "timestamp": datetime.utcnow().isoformat()
            }
        }
    })

def execute_task_locally(message):
    """Execute task locally (mock implementation)"""
    # Check if message includes file counting
    if 'count' in message.lower() and '.md' in message.lower():
        import os
        # Extract path from message if present
        path = r"D:\AI\02_Agent_skills\opencode-skills"
        if 'in' in message.lower():
            parts = message.split('in')
            if len(parts) > 1:
                potential_path = parts[-1].strip().strip('\'"')
                if os.path.exists(potential_path):
                    path = potential_path
        
        count = 0
        for root, dirs, files in os.walk(path):
            for f in files:
                if f.endswith('.md'):
                    count += 1
        return f"Found {count} .md files in {path}"
    
    return f"Task received: {message}. Full implementation requires OpenCode CLI integration."

@app.route('/health')
def health():
    """Health endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "a2a-proxy",
        "opencode_connected": False  # Will check OpenCode
    })

if __name__ == '__main__':
    print("="*60)
    print("A2A PROXY FOR OPENCODE")
    print("="*60)
    print()
    print("Server: http://localhost:8086")
    print("Agent Card: http://localhost:8086/.well-known/agent.json")
    print("A2A Endpoint: http://localhost:8086/a2a")
    print()
    print("Endpoints:")
    print("  POST /a2a       - A2A JSON-RPC endpoint")
    print("  GET  /health    - Health check")
    print()
    
    app.run(host='localhost', port=8086, debug=False)
