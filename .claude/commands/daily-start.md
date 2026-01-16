---
description: Daily session start with context loading
---

# Daily Session Start

Daily session initialization with context loading.

## Step 1: Load Context

Execute in parallel:

1. **Agent Tasks** - Read `Agent/Tasks.md` for open agent tasks
2. **Inbox** - Count files in vault root `/` (only `.md` files, no subdirectories, ignore CLAUDE.md and README.md)
3. **Last Session** - Find and read the newest log from `Agent/Logs/YYYY/MM - Mmm/KW WW/`

## Step 2: Summary

Present a compact overview:

```
📅 Daily Start - YYYY-MM-DD

**Agent Tasks:** X open

**Inbox:** X files to organize

**Last Session:** [Brief summary of last activities]
```

## Notes

- Inbox > 5 files: Recommend `/organize-notes`
