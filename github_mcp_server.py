#!/usr/bin/env python3
"""
GitHub MCP Server for Obsidian Integration
Handles code repos and knowledge repos separately
"""

import requests
import json
import os
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

# Config
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
OBSIDIAN_VAULT = "D:/Obsidian/Kirill"

class GitHubClient:
    def __init__(self, token):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
    
    def list_repos(self, username):
        """List user repositories"""
        url = f"{self.base_url}/users/{username}/repos"
        resp = requests.get(url, headers=self.headers)
        return resp.json() if resp.status_code == 200 else []
    
    def get_repo_info(self, owner, repo):
        """Get repository details"""
        url = f"{self.base_url}/repos/{owner}/{repo}"
        resp = requests.get(url, headers=self.headers)
        return resp.json() if resp.status_code == 200 else {}
    
    def get_readme(self, owner, repo):
        """Get README content"""
        url = f"{self.base_url}/repos/{owner}/{repo}/readme"
        resp = requests.get(url, headers=self.headers)
        if resp.status_code == 200:
            import base64
            content = resp.json().get("content", "")
            return base64.b64decode(content).decode("utf-8")
        return ""
    
    def list_issues(self, owner, repo, state="open"):
        """List repository issues"""
        url = f"{self.base_url}/repos/{owner}/{repo}/issues?state={state}"
        resp = requests.get(url, headers=self.headers)
        return resp.json() if resp.status_code == 200 else []

def create_obsidian_note(repo_info, repo_type, content=""):
    """Create Obsidian note for repository"""
    import sys
    sys.path.insert(0, r'D:\AI\Agents\OpenCode')
    from obsidian_client import ObsidianClient
    
    client = ObsidianClient(os.getenv("OBSIDIAN_API_KEY"))
    
    repo_name = repo_info.get("name", "unknown")
    owner = repo_info.get("owner", {}).get("login", "unknown")
    
    # Determine folder based on type
    if repo_type == "code":
        folder = f"03-GitHub/Code/{owner}"
    else:
        folder = f"03-GitHub/Knowledge/{owner}"
    
    # Create note content
    note = f"""---
created: {datetime.now().strftime('%Y-%m-%d')}
type: github-repo
repo_type: {repo_type}
repo_name: {repo_name}
owner: {owner}
url: {repo_info.get('html_url', '')}
language: {repo_info.get('language', 'Not specified')}
stars: {repo_info.get('stargazers_count', 0)}
updated: {repo_info.get('updated_at', '')}
status: imported
---

# {repo_name}

**Type:** {repo_type.upper()} Repository  
**Language:** {repo_info.get('language', 'Not specified')}  
**Stars:** {repo_info.get('stargazers_count', 0)}  
**GitHub:** [{owner}/{repo_name}]({repo_info.get('html_url', '')})

## Description
{repo_info.get('description', 'No description')}

## Key Files
```
📁 {repo_name}/
```

## Notes
{content}

## Related
- [[GitHub-Repos-Index]]

---
_Imported: {datetime.now().strftime('%Y-%m-%d %H:%M')}_
"""
    
    filename = f"{folder}/{repo_name}.md"
    client.write_file(filename, note)
    return filename

@app.route('/.well-known/agent.json')
def agent_card():
    return jsonify({
        "name": "github-obsidian-connector",
        "description": "GitHub to Obsidian integration with code/knowledge separation",
        "url": "http://localhost:8087",
        "version": "1.0.0",
        "capabilities": {
            "streaming": False,
            "pushNotifications": False,
            "stateTransitionHistory": True
        },
        "skills": [
            {"id": "github/import-repo", "name": "Import Repository", "tags": ["github", "obsidian"]},
            {"id": "github/sync-repos", "name": "Sync Repositories", "tags": ["github", "sync"]},
            {"id": "github/track-issues", "name": "Track Issues", "tags": ["github", "issues"]}
        ]
    })

@app.route('/mcp', methods=['POST'])
def handle_mcp():
    data = request.json
    method = data.get('method')
    params = data.get('params', {}).get('arguments', {})
    
    client = GitHubClient(GITHUB_TOKEN)
    
    if method == 'tools/call':
        tool_name = data.get('params', {}).get('name')
        
        if tool_name == 'github_list_repos':
            username = params.get('username', 'kirillyubarashkov')
            repos = client.list_repos(username)
            return jsonify({
                "content": [{"type": "text", "text": f"Found {len(repos)} repos for {username}"}],
                "isError": False
            })
        
        elif tool_name == 'github_import_repo':
            owner = params.get('owner')
            repo = params.get('repo')
            repo_type = params.get('repo_type', 'code')  # code or knowledge
            
            repo_info = client.get_repo_info(owner, repo)
            if repo_info:
                readme = client.get_readme(owner, repo)
                filename = create_obsidian_note(repo_info, repo_type, readme[:2000])
                return jsonify({
                    "content": [{"type": "text", "text": f"Imported {repo_type} repo to {filename}"}],
                    "isError": False
                })
        
        elif tool_name == 'github_track_issues':
            owner = params.get('owner')
            repo = params.get('repo')
            issues = client.list_issues(owner, repo)
            return jsonify({
                "content": [{"type": "text", "text": f"Found {len(issues)} open issues"}],
                "isError": False
            })
    
    return jsonify({"error": "Method not found"})

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "service": "github-obsidian-mcp"})

if __name__ == '__main__':
    print("[GitHub MCP] Starting on http://localhost:8087")
    print("[GitHub MCP] Endpoints:")
    print("  POST /mcp  - MCP protocol")
    print("  GET  /.well-known/agent.json  - Agent card")
    app.run(host='localhost', port=8087, debug=False)
