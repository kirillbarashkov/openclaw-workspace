import sys
import shutil
sys.path.insert(0, r'D:\AI\Agents\OpenCode')
from obsidian_client import ObsidianClient

client = ObsidianClient('199c92448026fb39f39fb5fade1f49c9d4dbf11946e8069218f043b1bd379eb2')

with open('github_index.md', 'r', encoding='utf-8') as f:
    content = f.read()

client.write_file('03-GitHub/00-Index.md', content)
print('[OK] Index saved to Obsidian')

print('\n=== GitHub + Obsidian Integration Ready ===')
print('MCP Server: http://localhost:8087')
print('Structure: 03-GitHub/Code/ and 03-GitHub/Knowledge/')
