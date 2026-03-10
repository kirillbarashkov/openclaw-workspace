---
created: 2026-03-04
type: index
title: GitHub Repositories Index
---

# GitHub Repositories

## Structure
```
03-GitHub/
├── Code/                    # Code repositories
│   ├── kirillyubarashkov/
│   └── opencode-ai/
├── Knowledge/               # Wiki, docs, notes repos
│   └── kirillyubarashkov/
└── GitHub-Integration.md   # This file
```

## Quick Actions
- [[GitHub-Import-Repo]] — Import new repository
- [[GitHub-Sync-All]] — Sync all repos

## Code Repositories
```dataview
table repo_name, language, stars, url
from "03-GitHub/Code"
where type = "github-repo"
sort stars desc
```

## Knowledge Repositories  
```dataview
table repo_name, language, stars, url
from "03-GitHub/Knowledge"
where type = "github-repo"
sort updated desc
```

## Integration
**MCP Server:** http://localhost:8087
**Tools:**
- github_import_repo — Import repository
- github_sync_repos — Sync all repos
- github_track_issues — Track issues
