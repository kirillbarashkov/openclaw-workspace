---
created: 2026-03-04
type: research
title: Obsidian + GitHub Integration Options
---

# Obsidian + GitHub Integration

## Вариант 1: Obsidian Git (Community Plugin) ⭐ Рекомендуется

**Установка:**
1. Settings → Community Plugins → Browse
2. Найти "Obsidian Git"
3. Install → Enable

**Возможности:**
- Автоматический commit/push при изменениях
- Backup vault в GitHub репозиторий
- История изменений
- Работа с ветками

**Настройка:**
```bash
# В папке vault
gh repo create obsidian-vault --private
gh auth login
git init
git remote add origin https://github.com/username/obsidian-vault.git
```

---

## Вариант 2: MCP Integration (Наш подход)

Создать MCP server для GitHub API:

### Инструменты:
- `github/list_repos` — список репозиториев
- `github/clone_repo` — клонирование в vault
- `github/pull_changes` — подтягивать обновления
- `github/create_issue` — создавать issue
- `github/read_file` — читать файлы из репо

### Использование:
```
Мефа, подтяни репо "opencode-ai/opencode" в Obsidian/03-GitHub/
```

---

## Вариант 3: GitHub Actions + Obsidian REST API

**Workflow:**
1. GitHub Action следит за изменениями в репо
2. При push → вызывает Obsidian Local REST API
3. Obsidian создаёт/обновляет заметку

---

## Сравнение

| Способ | Сложность | Автоматизация | Направление |
|--------|-----------|---------------|-------------|
| Obsidian Git | Лёгкая | Да | Obsidian → GitHub |
| MCP Server | Средняя | Через меня | Двусторонняя |
| GitHub Actions | Сложная | Да | GitHub → Obsidian |

---

## Что предпочитаешь?

**A.** Настроить Obsidian Git (быстро, просто)
**B.** Создать MCP интеграцию (гибко, через меня)
**C.** Обе интеграции + webhook для автоматики
