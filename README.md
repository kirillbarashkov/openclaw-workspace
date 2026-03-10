# OpenClaw Workspace - MEFA Agent

Personal workspace for MEFA (Мефодий) AI agent with integrations:

## Integrations
- **Obsidian** - Knowledge base via REST API (port 27123)
- **OpenCode** - Coding agent via MCP/A2A
- **GitHub** - Repository sync via API

## Architecture
```
Kirill (Level 0)
    |
MEFA (Level 1) - This agent
    |
    |---> Obsidian (Level 2) - Knowledge
    |---> OpenCode (Level 3) - Coding
    |---> GitHub (Level 4) - Repositories
```

## Files
- `AGENTS.md`, `SOUL.md`, `IDENTITY.md` - Agent configuration
- `a2a_*.py` - A2A protocol servers
- `github_*.py` - GitHub integrations
- `memory/` - Session logs

## Status
✅ MCP Server (port 8085)
✅ A2A Proxy (port 8086)  
✅ GitHub MCP (port 8087)
