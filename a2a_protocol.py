#!/usr/bin/env python3
"""
A2A (Agent-to-Agent) Protocol Implementation for OpenCode Integration
Based on Google A2A protocol specification
"""

import json
import requests
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum

class A2ATaskState(Enum):
    SUBMITTED = "submitted"
    WORKING = "working"
    INPUT_REQUIRED = "input-required"
    COMPLETED = "completed"
    CANCELED = "canceled"
    FAILED = "failed"
    UNKNOWN = "unknown"

@dataclass
class A2AArtifact:
    """Artifact produced by agent"""
    name: str
    parts: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None
    append: Optional[bool] = None
    last_chunk: Optional[bool] = None

@dataclass
class A2AMessage:
    """A2A message structure"""
    role: str  # "user" or "agent"
    parts: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class A2ATask:
    """A2A task representation"""
    id: str
    sessionId: str
    status: Dict[str, Any]
    history: Optional[List[A2AMessage]] = None
    artifacts: Optional[List[A2AArtifact]] = None
    metadata: Optional[Dict[str, Any]] = None

class A2AAgentCard:
    """Agent capability description"""
    
    def __init__(self, name: str, description: str, url: str, version: str = "1.0"):
        self.name = name
        self.description = description
        self.url = url
        self.version = version
        self.capabilities = {
            "streaming": False,
            "pushNotifications": False,
            "stateTransitionHistory": False
        }
        self.skills = []
        
    def add_skill(self, name: str, description: str, tags: List[str] = None):
        self.skills.append({
            "id": f"{self.name}/{name}",
            "name": name,
            "description": description,
            "tags": tags or []
        })
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "url": self.url,
            "version": self.version,
            "capabilities": self.capabilities,
            "skills": self.skills
        }

class A2AClient:
    """A2A Client for communicating with agents"""
    
    def __init__(self, agent_url: str):
        self.agent_url = agent_url
        self.session = requests.Session()
        
    def get_agent_card(self) -> Optional[A2AAgentCard]:
        """Fetch agent capabilities"""
        try:
            response = self.session.get(f"{self.agent_url}/.well-known/agent.json", timeout=10)
            if response.status_code == 200:
                data = response.json()
                card = A2AAgentCard(
                    name=data.get("name", "unknown"),
                    description=data.get("description", ""),
                    url=self.agent_url,
                    version=data.get("version", "1.0")
                )
                card.capabilities = data.get("capabilities", {})
                for skill in data.get("skills", []):
                    card.add_skill(skill["name"], skill["description"], skill.get("tags", []))
                return card
        except Exception as e:
            print(f"[A2A] Error fetching agent card: {e}")
        return None
    
    def send_task(self, message: str, session_id: Optional[str] = None, 
                  task_id: Optional[str] = None) -> A2ATask:
        """Send task to agent"""
        task_id = task_id or str(uuid.uuid4())
        session_id = session_id or str(uuid.uuid4())
        
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tasks/send",
            "params": {
                "id": task_id,
                "sessionId": session_id,
                "message": {
                    "role": "user",
                    "parts": [{"type": "text", "text": message}]
                }
            }
        }
        
        try:
            response = self.session.post(
                f"{self.agent_url}",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=300
            )
            response.raise_for_status()
            data = response.json()
            
            if "error" in data:
                raise Exception(f"A2A Error: {data['error']}")
                
            result = data.get("result", {})
            return A2ATask(
                id=result.get("id", task_id),
                sessionId=result.get("sessionId", session_id),
                status=result.get("status", {"state": "unknown"}),
                artifacts=result.get("artifacts", [])
            )
        except Exception as e:
            print(f"[A2A] Error sending task: {e}")
            raise
    
    def get_task(self, task_id: str) -> A2ATask:
        """Get task status and result"""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tasks/get",
            "params": {"id": task_id}
        }
        
        response = self.session.post(
            f"{self.agent_url}",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        
        result = data.get("result", {})
        return A2ATask(
            id=result.get("id", task_id),
            sessionId=result.get("sessionId", ""),
            status=result.get("status", {"state": "unknown"}),
            history=result.get("history", []),
            artifacts=result.get("artifacts", [])
        )

class OpenCodeA2AAdapter:
    """Adapter for OpenCode to work as A2A agent"""
    
    def __init__(self, opencode_url: str = "http://localhost:8082"):
        self.opencode_url = opencode_url
        self.session = requests.Session()
        
    def create_agent_card(self) -> Dict[str, Any]:
        """Create agent card for OpenCode"""
        return {
            "name": "opencode-coding-agent",
            "description": "OpenCode coding agent with A2A protocol support",
            "url": self.opencode_url,
            "version": "1.1.41",
            "capabilities": {
                "streaming": True,
                "pushNotifications": False,
                "stateTransitionHistory": True
            },
            "skills": [
                {
                    "id": "opencode/code-generation",
                    "name": "Code Generation",
                    "description": "Generate code based on requirements",
                    "tags": ["coding", "generation", "python", "javascript"]
                },
                {
                    "id": "opencode/code-review",
                    "name": "Code Review",
                    "description": "Review and improve existing code",
                    "tags": ["review", "refactoring"]
                },
                {
                    "id": "opencode/debugging",
                    "name": "Debugging",
                    "description": "Find and fix bugs in code",
                    "tags": ["debug", "fix", "error"]
                }
            ]
        }
    
    def handle_task(self, task_request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming A2A task and delegate to OpenCode"""
        params = task_request.get("params", {})
        task_id = params.get("id")
        message = params.get("message", {})
        parts = message.get("parts", [])
        
        # Extract text from message
        text_parts = [p.get("text", "") for p in parts if p.get("type") == "text"]
        user_message = " ".join(text_parts)
        
        try:
            # Send to OpenCode
            result = self._call_opencode(user_message)
            
            return {
                "jsonrpc": "2.0",
                "id": task_request.get("id"),
                "result": {
                    "id": task_id,
                    "status": {
                        "state": "completed",
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    "artifacts": [{
                        "name": "opencode-result",
                        "parts": [{"type": "text", "text": result}]
                    }]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": task_request.get("id"),
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
    
    def _call_opencode(self, message: str) -> str:
        """Call OpenCode via HTTP API"""
        # Using OpenCode's HTTP API
        # This is a placeholder - actual implementation depends on OpenCode's API
        payload = {
            "message": message,
            "agent": "general"
        }
        
        response = self.session.post(
            f"{self.opencode_url}/run",
            json=payload,
            timeout=300
        )
        response.raise_for_status()
        return response.json().get("response", "No response")


if __name__ == "__main__":
    # Test A2A client
    print("="*60)
    print("A2A PROTOCOL TEST")
    print("="*60)
    
    # Create adapter
    adapter = OpenCodeA2AAdapter("http://localhost:8082")
    card = adapter.create_agent_card()
    print(f"\nAgent: {card['name']}")
    print(f"Skills: {len(card['skills'])}")
    for skill in card['skills']:
        print(f"  - {skill['name']}: {skill['description'][:50]}...")
    
    print("\n[OK] A2A Protocol implementation ready")
