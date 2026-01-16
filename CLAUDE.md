# Obsidian Vault: Knowledge Base

This is an **Obsidian vault** serving as a Knowledge Base and Second Brain for personal and professional knowledge management.

## Purpose

- Organizing information and todo tasks
- Creating concepts and documentation
- Knowledge management and note-taking
- Daily work logging and task tracking

---

## Vault Structure

| Directory     | Purpose                                                       |
| ------------- | ------------------------------------------------------------- |
| [vault-root]  | Main knowledge base (PARA-based structure, see below)         |
| `Agent/`      | **Claude agent memory** - local rules, tasks, logs, knowledge |
| `Daily/`      | Daily notes: `YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md`          |
| `Templates/`  | Obsidian templates                                            |
| `Excalidraw/` | Diagrams and visual drawings                                  |

### PARA Structure (Top-Level)

| Directory    | Purpose                                                                    |
| ------------ | -------------------------------------------------------------------------- |
| `Projects/`  | Active initiatives with defined outcomes                                   |
| `Areas/`     | Ongoing responsibilities: `partners/`, `products/`, `teams/`, `processes/` |
| `Resources/` | Reference material: `technical/`, `domain/`, `tooling/`                    |
| `Meetings/`  | Meeting notes: `recurring/`, `ad-hoc/`                                     |
| `Archive/`   | Completed/deprecated content                                               |
| `WIP/`       | Work in progress, temporary working files                                  |

### Key Files

- `Tasks.md` - Central task overview (Obsidian Tasks plugin)
- `Agent/Agent.md` - Local agent rules and memory

---

## Agent Behavior

### Session Logging

**Fully automated via Hook** - no manual logging required.

The `session-logger.py` hook automatically captures session activity:
- Triggered on SessionStart, UserPromptSubmit, and SessionEnd
- Extracts turns from transcript and queues them for processing
- Worker process writes to log files asynchronously

Logs location: `Agent/Logs/YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md`

### Language

- **Guidelines/instructions:** English (better model comprehension)
- **Domain content:** Adapt to user's language preference
- **Conversation:** User's preferred language
- **Important!:** Adapt to existing content language when editing

---

## Tools & Integration

### Information Gathering Priority

1. **Obsidian Vault** - Check local knowledge first
   - Use `mcp__obsidian__search_vault_smart` for domain/conceptual searches
   - Use `mcp__obsidian__search_vault_simple` for keyword/exact matches
2. **External documentation** - Company wikis if configured
3. **Issue trackers** - If configured via workers
4. **Web Search** - Only if above sources insufficient

### MCP Servers

Available MCP tools (use as needed):
- `mcp__obsidian__*` - Vault operations **(default for all vault file access)**

**Known issue:** `mcp__obsidian__patch_*_file` tools may introduce duplicate blank lines. After using these tools, verify the result and fix if necessary.

### Workers

Workers are isolated Claude instances with dedicated MCP configuration, started via `run-worker.sh`. Each worker has:
- `CLAUDE.md` - Worker instructions (loaded via `--append-system-prompt`)
- `.mcp.json` - Dedicated MCP servers
- `settings.json` - Permissions

Example workers (customize for your needs):
- `jira-reader` - Read-only issue tracker access
- `research` - Multi-source research
- `summarizer` - Text summarization (no MCP, pure text processing)

---

## Working Guidelines

### Vault File Access

**Always use Obsidian MCP tools** for reading and writing vault files:
- `mcp__obsidian__get_vault_file` - Read files
- `mcp__obsidian__create_vault_file` - Create/overwrite files
- `mcp__obsidian__append_to_vault_file` - Append content
- `mcp__obsidian__patch_vault_file` - Modify sections (verify result for duplicate blank lines)
- `mcp__obsidian__search_vault_simple` / `search_vault_smart` - Search content

Avoid direct filesystem tools (Read, Write, Edit) for vault files unless Obsidian MCP is unavailable.

### Editing Notes

- Preserve wiki-link syntax: `[[Note Name]]`
- Preserve frontmatter YAML
- Keep task checkbox format for Tasks plugin
- Respect Templater syntax in templates

### Frontmatter Format

Tags in frontmatter must be valid YAML lists, not comma-separated strings:

```yaml
# Correct - YAML list
tags:
  - concept
  - topic
  - documentation

# Wrong - comma-separated (will not work)
tags: concept, topic, documentation
```

### Diagrams

- **Always use Mermaid** for diagrams in markdown files
- Obsidian renders Mermaid natively

### Creating Notes - Inbox Workflow

**Quick capture:** Save new notes directly to vault root `/` (inbox)

**Protected files:** `CLAUDE.md` and `README.md` in vault root are NEVER moved by organize-notes.

**Meeting transcripts:** NEVER delete original meeting transcripts from inbox. When creating a summary, archive the original to `Archive/transcripts/YYYY-MM/` instead of deleting.

**Organization:** Run `/organize-notes` to process inbox files:
- Agent analyzes content and determines best location
- Merges into existing files or creates new ones in proper subfolder
- Enriches content with context from related sources
- Archives originals to `Archive/inbox/YYYY-MM/`
- Auto-executes with high confidence, asks only when uncertain

**Special types (bypass inbox):**

| Type | Location | Format |
|------|----------|--------|
| Daily notes | `Daily/YYYY/MM - Mmm/KW WW/` | `YYYY-MM-DD-Day.md` |
| Agent memory/logs | `Agent/` subfolders | Per Agent structure |

> [!warning] WIP folder is user-managed
> The `WIP/` folder is managed by the user for their own drafts and work-in-progress files.
> **AI-generated new files should be placed in the vault root (inbox)**, not directly in `WIP/`.
> The user will organize them via `/organize-notes` or move them manually to `WIP/` if needed.

**Folder structure reference (for /organize-notes):**
- `Projects/` - Initiatives with defined end goals
- `Areas/partners/` - Partner integrations
- `Areas/products/` - Product areas
- `Areas/teams/` - Team notes, people
- `Areas/processes/` - Processes, roadmaps
- `Resources/technical/` - Code, technical docs
- `Resources/domain/` - Business concepts
- `Resources/tooling/` - Tool documentation
- `Meetings/recurring/` or `Meetings/ad-hoc/`
- `WIP/` - Temporary working files, drafts in progress

**After any file operation:** Ensure correct git status:
- New/modified files: `git add <file>`
- Deletions: `git rm <file>` (for tracked files)
- Renames: `git mv <old> <new>`
- Verify with `git status` if unsure about tracking state

### Research Results

For research with external links, **create a summary note** in `/` (inbox):
- Include all relevant links
- Use descriptive filename with date if time-relevant
- Will be organized by `/organize-notes` later

### Task Syntax (Obsidian Tasks Plugin)

```markdown
- [ ] Task description
- [ ] #daily Recurring task
- [ ] Task with due date 📅 2024-11-29
- [x] Completed ✅ 2024-11-28
- [-] Cancelled ❌ 2024-11-28
```

### Answering Questions About Work Done

**Explicit task questions** → Use `task-query` skill:
- "What tasks did I complete?"
- "What are my open tasks?"
- "Tasks about [topic]?"

The skill uses Dataview queries against `file.tasks` to find real checkbox tasks with completion dates and comments.

**General work overview** → Combine multiple sources:
1. **Tasks** (via `task-query` skill) - completed checkbox items with outcomes
2. **Session Logs** (`Agent/Logs/`) - detailed interaction history
3. **Daily Notes** (`Daily/`) - daily context and notes

---

## Domain Context

### Customization Points

This section should be customized for your specific use case:

- **Role:** Your role/position
- **Project:** Your main project identifier
- **Team:** Your team name
- **Communication channels:** Relevant Slack channels, etc.

### Example Domain Context

```markdown
### Team: Example Team

**Team Name**
- **Role:** Your Role
- **Project:** PROJECT-KEY
- **Communication:** #team-channel
```
