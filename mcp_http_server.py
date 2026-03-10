#!/usr/bin/env python3
"""
MCP-Core Server - HTTP/SSE Transport
Provides MCP interface over HTTP for OpenCode integration
"""

import json
import asyncio
from typing import Any, Dict, List

# Simple HTTP server without external dependencies
import http.server
import socketserver
import threading

import sys
sys.path.insert(0, r'D:\AI\Agents\OpenCode')
from obsidian_client import ObsidianClient

OBSIDIAN_API_KEY = "199c92448026fb39f39fb5fade1f49c9d4dbf11946e8069218f043b1bd379eb2"

class MefaMCPServer:
    def __init__(self, host="localhost", port=8085):
        self.host = host
        self.port = port
        self.obsidian = ObsidianClient(OBSIDIAN_API_KEY)
        
    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "list_pending_tasks",
                "description": "List all pending tasks from Obsidian",
                "inputSchema": {"type": "object", "properties": {}}
            },
            {
                "name": "get_task_count",
                "description": "Get total count of tasks",
                "inputSchema": {"type": "object", "properties": {}}
            }
        ]
        
    def call_tool(self, name: str, arguments: Dict) -> dict:
        if name == "list_pending_tasks":
            try:
                files = self.obsidian.list_files("00-System/01-Mefa/04-Delegation")
                tasks = [f for f in files if f.endswith('.md')]
                return {
                    "content": [{"type": "text", "text": f"Found {len(tasks)} tasks: {', '.join(tasks[:5])}"}],
                    "isError": False
                }
            except Exception as e:
                return {
                    "content": [{"type": "text", "text": f"Error: {str(e)}"}],
                    "isError": True
                }
        elif name == "get_task_count":
            try:
                files = self.obsidian.list_files("00-System/01-Mefa/04-Delegation")
                count = len([f for f in files if f.endswith('.md')])
                return {
                    "content": [{"type": "text", "text": f"Total tasks: {count}"}],
                    "isError": False
                }
            except Exception as e:
                return {
                    "content": [{"type": "text", "text": f"Error: {str(e)}"}],
                    "isError": True
                }
        return {
            "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
            "isError": True
        }
        
    def run(self):
        from flask import Flask, request, jsonify, Response
        
        app = Flask(__name__)
        
        @app.route('/health')
        def health():
            return jsonify({"status": "ok", "server": "mefa-mcp-core"})
            
        @app.route('/tools/list', methods=['GET', 'POST'])
        def tools_list():
            return jsonify({"tools": self.list_tools()})
            
        @app.route('/tools/call', methods=['POST'])
        def tools_call():
            data = request.json
            result = self.call_tool(data.get('name'), data.get('arguments', {}))
            return jsonify(result)
            
        @app.route('/sse')
        def sse():
            def event_stream():
                init_event = {
                    "jsonrpc": "2.0",
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "serverInfo": {
                            "name": "mefa-mcp-core",
                            "version": "1.0.0"
                        }
                    }
                }
                yield f"data: {json.dumps(init_event)}\n\n"
                
            return Response(event_stream(), mimetype='text/event-stream')
        
        print(f"[MCP-Core] Starting HTTP server on http://{self.host}:{self.port}")
        print(f"[MCP-Core] Health check: http://{self.host}:{self.port}/health")
        app.run(host=self.host, port=self.port, debug=False)


if __name__ == "__main__":
    server = MefaMCPServer()
    server.run()
