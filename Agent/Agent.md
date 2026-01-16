---
created: YYYY-MM-DDTHH:MM
updated: YYYY-MM-DDTHH:MM
tags:
  - agent
  - memory
---

# Agent Local Rules

This file contains local rules and overrides for the AI agent in this vault.

## Identity

- **User:** Your Name
- **Role:** Your Role

## Preferences

### Timestamp Handling
- Prefer ISO format: `YYYY-MM-DDTHH:MM`
- Use local timezone

### File Operations
- Always use git commands for tracked files
- Prefer Obsidian MCP over direct file operations

### Language
- Conversation: User's preferred language
- Technical content: English

## Protected Files

Never modify or move:
- `/CLAUDE.md`
- `/README.md`

## Storage Preferences

- New notes: vault root `/` (inbox)
- Daily notes: `Daily/YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md`
- Agent logs: `Agent/Logs/YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md`
