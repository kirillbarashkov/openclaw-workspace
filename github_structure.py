import sys
sys.path.insert(0, r'D:\AI\Agents\OpenCode')
from obsidian_client import ObsidianClient

client = ObsidianClient('199c92448026fb39f39fb5fade1f49c9d4dbf11946e8069218f043b1bd379eb2')

# Create folders
folders = [
    '03-GitHub',
    '03-GitHub/Code',
    '03-GitHub/Knowledge', 
    '03-GitHub/Code/kirillyubarashkov',
    '03-GitHub/Code/opencode-ai',
    '03-GitHub/Knowledge/kirillyubarashkov',
]

for folder in folders:
    try:
        client.write_file(f'{folder}/.gitkeep', '')
        print(f'[OK] {folder}/')
    except:
        pass

print('\nFolders created!')
