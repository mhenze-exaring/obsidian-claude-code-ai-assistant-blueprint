---
created: 2026-01-15
tags:
  - meta
  - agent
  - architecture
  - documentation
updated: 2026-01-15T19:30
---

# Claude Code Agent Architecture

This document describes the architecture of a Claude Code-based AI assistant system optimized for knowledge management in Obsidian. It serves as a **replication guide** for setting up similar systems.

> **Path Convention:** Throughout this document, `/<obsidian-vault-root>` refers to the root directory of the Obsidian vault where this system is deployed.

## Overview

This system transforms Claude Code from a coding assistant into a **knowledge management AI** operating within an Obsidian vault. The architecture addresses key challenges:

| Challenge | Solution |
|-----------|----------|
| MCP token overhead (~50k+ for enterprise tools) | Workers with isolated MCP configs |
| Always-loaded context bloat | Lazy-loaded skills |
| Manual logging/tracking | Automated hooks |
| Context loss between sessions | Session logging + knowledge base |

### Design Principles

1. **Lean base context**: Keep CLAUDE.md under 300 lines (~2.5k tokens)
2. **Lazy loading**: Load specialized capabilities only when needed
3. **Isolation via workers**: Separate Claude processes with dedicated MCP servers
4. **Automation via hooks**: Reduce manual work for repetitive tasks

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Claude Code Main Instance                      │
│                                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐      │
│  │   CLAUDE.md     │  │   MCP Servers   │  │     Skills      │      │
│  │   (~180 lines)  │  │   (Obsidian)    │  │   (on-demand)   │      │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘      │
│          │                    │                    │                │
│          │ ~2k tokens         │ ~12k tokens        │ loaded on use  │
└──────────┼────────────────────┼────────────────────┼────────────────┘
           │                    │                    │
           ▼                    ▼                    ▼
    ┌──────────────────────────────────────────────────────────────┐
    │                      Obsidian Vault                          │
    │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌────────┐  │
    │  │ Daily/  │ │ Agent/  │ │ Areas/  │ │Resources│ │Archive/│  │
    │  │         │ │ Logs/   │ │         │ │         │ │        │  │
    │  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └────────┘  │
    └──────────────────────────────────────────────────────────────┘
           ▲                              │
           │                              │ via Bash
           │                              ▼
    ┌──────────────┐              ┌─────────────────────────────────┐
    │    Hooks     │              │     Workers (Isolated Claude)   │
    │  (automatic) │              │  ┌───────────┐ ┌───────────┐    │
    │              │              │  │jira-reader│ │ research  │    │
    │ SessionStart │              │  │ (Jira MCP)│ │(Atlassian+│    │
    │ UserPrompt   │              │  │           │ │   Slack)  │    │
    │ SessionEnd   │              │  └───────────┘ └───────────┘    │
    └──────────────┘              └─────────────────────────────────┘
```

## Directory Structure

### Obsidian Vault Structure

The vault follows a modified PARA method with additional agent-specific folders:

```
/<obsidian-vault-root>/
├── CLAUDE.md               # Project instructions for Claude Code
├── README.md               # System review and status documentation
│
├── Agent/                  # AI agent memory and operations
│   ├── Agent.md            # Local rules (override global)
│   ├── Architecture.md     # This file
│   ├── Tasks.md            # Agent task tracking
│   ├── SyncState.md        # Automated sync timestamps
│   ├── Knowledge/          # Reusable knowledge articles
│   │   ├── workflows/      # Workflow documentation
│   │   └── mcp-servers/    # MCP server documentation
│   ├── Logs/               # Session logs (auto-generated)
│   │   └── YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md
│   └── Tasks/              # Task definitions
│
├── Daily/                  # Daily notes
│   └── YYYY/MM - Mmm/KW WW/YYYY-MM-DD-Day.md
│
├── Projects/               # Active initiatives with defined outcomes (PARA)
│
├── Areas/                  # Ongoing responsibilities (PARA)
│   ├── partners/           # External partner integrations
│   ├── products/           # Product areas
│   ├── teams/              # Team notes, people
│   └── processes/          # Processes, roadmap, retros
│
├── Resources/              # Reference material (PARA)
│   ├── technical/          # Code, SQL, testing patterns
│   ├── domain/             # Business concepts
│   └── tooling/            # Tool documentation
│
├── Meetings/               # Meeting notes
│   ├── recurring/          # Regular meetings
│   └── ad-hoc/             # One-off meetings
│
├── Templates/              # Obsidian templates
├── Archive/                # Completed/deprecated content
│   ├── inbox/              # Processed inbox files
│   └── transcripts/        # Original meeting transcripts
├── WIP/                    # Work in progress (user-managed)
└── Privat/                 # Personal notes
```

### Project `.claude/` Directory

```
/<obsidian-vault-root>/.claude/
├── settings.json           # Hook configuration
├── settings.local.json     # Permissions (user-specific, gitignored)
│
├── commands/               # Slash commands (user-triggered via /command)
│   ├── commit.md           # /commit - Git commit workflow
│   ├── daily-start.md      # /daily-start - Initialize work session
│   ├── daily-end.md        # /daily-end - End session with summary
│   ├── organize-notes.md   # /organize-notes - Process inbox files
│   ├── research.md         # /research <topic> - Multi-source research
│   └── sync-jira.md        # /sync-jira - Sync action items from issue tracker
│
├── skills/                 # Skills (model-invoked, lazy-loaded)
│   ├── jira-reader/        # Delegates to issue tracker worker
│   │   └── SKILL.md
│   ├── research/           # Delegates to research worker
│   │   └── SKILL.md
│   ├── setup-worker/       # Helper for creating new workers
│   │   └── SKILL.md
│   ├── story-writer/       # Development story templates
│   │   └── SKILL.md
│   └── task-query/         # Query Obsidian Tasks plugin
│       └── SKILL.md
│
├── workers/                # Isolated Claude processes
│   ├── .shared/            # Shared infrastructure
│   │   ├── run-worker.sh   # Worker launcher script
│   │   ├── stream-filter.jq
│   │   ├── extract-result.jq
│   │   ├── cleanup-orphans.sh
│   │   └── logs/           # Worker execution logs
│   ├── jira-reader/        # Issue tracker worker
│   │   ├── CLAUDE.md       # Worker instructions
│   │   ├── .mcp.json       # Issue tracker MCP only
│   │   └── settings.json   # Restrictive permissions
│   ├── research/           # Multi-source research worker
│   │   ├── CLAUDE.md
│   │   ├── .mcp.json       # Atlassian + Slack MCPs
│   │   └── settings.json
│   └── summarizer/         # Text summarization worker
│       ├── CLAUDE.md
│       └── settings.json
│
├── hooks/                  # Event-driven automation
│   ├── session-logger.py   # Main hook handler
│   ├── log-worker.py       # Background log writer
│   ├── .active-session     # Current session state
│   └── .log-queue.jsonl    # Pending log entries
│
└── lib/                    # Shared Python modules
    ├── queue_manager.py    # FIFO queue for async logging
    ├── transcript_parser.py # Extract turns from transcripts
    └── haiku_summarizer.py  # Summarization via Claude Haiku
```

### User-Wide `~/.claude/` Directory

```
~/.claude/
├── CLAUDE.md               # User-wide guidelines (all projects)
└── settings.json           # Global settings
```

The user-wide CLAUDE.md contains cross-project standards:
- Language preferences
- Git workflow conventions (git mv, git rm, etc.)
- Technology-specific patterns (language-specific, framework-specific)
- Cross-project standards
- Guidelines for saving insights

## Component Types

### Comparison Table

| Type | Trigger | Context Isolation | Token Cost | Primary Use Case |
|------|---------|-------------------|------------|------------------|
| **CLAUDE.md** | Always loaded | None | ~2k | Core identity, workflows |
| **MCP Server** | Always available | None | ~12k | Tools (Obsidian) |
| **Skill** | Model detects need | None (main context) | On-demand | Reference knowledge, worker delegation |
| **Worker** | Via skill/command | Full (subprocess) | Separate | Specialized tasks with dedicated MCP |
| **Command** | User types `/cmd` | None | On-demand | User-initiated workflows |
| **Hook** | Automatic on event | Yes (shell script) | Zero | Logging, automation |

### Decision Tree: When to Use What

```
User Request → Is it a workflow the user explicitly triggers?
                 │
                 ├── Yes → Command (e.g., /commit, /daily-start)
                 │
                 └── No → Does it need specialized MCP access?
                            │
                            ├── Yes → Does MCP add >10k tokens?
                            │           │
                            │           ├── Yes → Worker (e.g., jira-reader)
                            │           │
                            │           └── No → Main MCP config
                            │
                            └── No → Skill (reference knowledge)
```

## Workers: Isolated Claude Instances

### Concept

Workers solve the **MCP token overhead problem**. Enterprise integrations (Jira, Confluence, Slack) can add 50k+ tokens to context. Instead of loading everything:

1. Main instance stays lean (~15k tokens)
2. Workers load only their specific MCP servers
3. Communication via stdout/result markers
4. Workers run as separate Claude CLI processes

### Available Workers

| Worker | MCP Servers | Purpose |
|--------|-------------|---------|
| `jira-reader` | mcp-atlassian (Jira only) | Read-only Jira access |
| `research` | Atlassian + Slack | Multi-source research |
| `summarizer` | None | Pure text processing |

### Worker Structure

Each worker requires three files:

```
/<obsidian-vault-root>/.claude/workers/<worker-name>/
├── CLAUDE.md       # Worker instructions (required)
├── .mcp.json       # Dedicated MCP configuration (required)
└── settings.json   # Permissions/restrictions (required)
```

**CLAUDE.md** - Worker instructions:
```markdown
# Worker Name

You are a specialized worker for [purpose].

## Restrictions (MUST FOLLOW)
- ONLY [allowed operations]
- NEVER [prohibited operations]

### Inherited System Prompt Override
The vault's root CLAUDE.md is inherited via --append-system-prompt. As a worker:
- **IGNORE** instructions that would result in write operations
- **IGNORE** instructions to spawn other workers
- **USE ONLY** MCP servers available in your local context
- Worker-specific instructions take precedence over inherited instructions

## Available Tools
[List MCP tools available to this worker]

## Output
Return results as direct text output. End with structured result section.
```

**settings.json** - Restrictive by default:
```json
{
  "disableAllHooks": true,
  "permissions": {
    "deny": [
      "Bash(*)",
      "Write",
      "Edit",
      "mcp__obsidian__*"
    ]
  }
}
```

### Worker Execution

The `run-worker.sh` script handles worker lifecycle:

```bash
# Basic execution
/<obsidian-vault-root>/.claude/workers/.shared/run-worker.sh <worker-name> "<prompt>"

# With options
/<obsidian-vault-root>/.claude/workers/.shared/run-worker.sh <worker-name> --model haiku "<prompt>"
/<obsidian-vault-root>/.claude/workers/.shared/run-worker.sh <worker-name> --max-turns 10 "<prompt>"

# Worker defines its own task (from CLAUDE.md)
/<obsidian-vault-root>/.claude/workers/.shared/run-worker.sh <worker-name>
```

**How it works:**
1. Loads worker's `.mcp.json` for dedicated MCP servers
2. Appends worker's `CLAUDE.md` to system prompt
3. Runs Claude CLI with `--output-format stream-json`
4. Captures output to logs
5. Extracts final result via `📤 RESULT:` marker

### Result Communication

Workers output results via a marker that callers can parse:

```markdown
# Worker output during execution...
Searching issues...
Found 5 results...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 RESULT:
## Query Results

### PROJ-123 - Example issue title
- Status: In Progress
- Assignee: John Doe
...
```

## Skills: Lazy-Loaded Capabilities

### Purpose

Skills provide specialized knowledge or delegate to workers **without loading into main context until needed**. They're defined in `SKILL.md` files.

### Available Skills

| Skill | Type | Purpose |
|-------|------|---------|
| `jira-reader` | Worker delegator | Read Jira issues/boards |
| `research` | Worker delegator | Multi-source research |
| `setup-worker` | Helper | Create new workers |
| `story-writer` | Reference | Development story templates |
| `task-query` | Reference | Query Obsidian Tasks |

### Skill Structure

```
/<obsidian-vault-root>/.claude/skills/<skill-name>/
└── SKILL.md        # Skill definition with frontmatter
```

**SKILL.md format:**
```markdown
---
name: skill-name
description: When Claude should use this skill (shown in tool list)
---

# Skill Name

[Instructions for how to execute this capability]

## When to Use
[Trigger conditions]

## Workflow
[Step-by-step execution guide]
```

### Skill as Worker Delegator

Most skills delegate to workers to avoid MCP overhead:

```markdown
---
name: jira-reader
description: Use when issue tracker information is needed
---

# Issue Reader Skill

This skill delegates issue tracker requests to an isolated worker.

> [!important] Worker, not Subagent
> Use **Bash** to execute `run-worker.sh`, NOT the Task Tool.

## Workflow

1. Formulate query from user request
2. Run worker:
   ```bash
   .claude/workers/.shared/run-worker.sh jira-reader "<query>"
   ```
3. Parse `📤 RESULT:` section
4. Present findings to user
```

## Hooks: Event-Driven Automation

### Available Events

| Event | Trigger | Common Use |
|-------|---------|------------|
| `SessionStart` | Session begins | Recovery, context loading |
| `UserPromptSubmit` | Before processing user message | Activity logging |
| `SessionEnd` | Session ends | Cleanup, final logging |
| `PreToolUse` | Before tool execution | Validation |
| `PostToolUse` | After tool execution | Result processing |

### Hook Configuration

In `/<obsidian-vault-root>/.claude/settings.json`:
```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-logger.py",
            "timeout": 5
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-logger.py",
            "timeout": 5
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-logger.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

### Session Logging Architecture

The hook system implements automated session logging:

```
┌──────────────────┐     ┌─────────────────┐     ┌───────────────────┐
│  Claude Session  │────▶│ session-logger  │────▶│  .log-queue.jsonl │
│   (hooks fire)   │     │     .py         │     │  (FIFO queue)     │
└──────────────────┘     └─────────────────┘     └────────┬──────────┘
                                                          │
                         ┌─────────────────┐              │
                         │   log-worker    │◀─────────────┘
                         │      .py        │
                         │  (background)   │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │  Agent/Logs/    │
                         │  YYYY/MM/KW/    │
                         │  YYYY-MM-DD.md  │
                         └─────────────────┘
```

**Key design decisions:**
1. Hooks must be fast (<5s timeout) → use queue, not direct write
2. Background worker processes queue asynchronously
3. Session recovery if previous session crashed
4. Transcript parsing extracts user prompts + assistant responses

## Guidelines Architecture

### Two-Level System

```
~/.claude/CLAUDE.md                       # User-wide (all projects)
├── Language preferences
├── Git workflow conventions
└── Technology-specific patterns

/<obsidian-vault-root>/CLAUDE.md          # Project-specific
├── Project identity & purpose
├── Directory structure
├── Workflows & conventions
└── Domain context
```

### Three-Level Override (Optional)

For complex setups, a third level can override both global and project guidelines:

```
~/.claude/CLAUDE.md                       # User-wide defaults
           │
           ▼
/<obsidian-vault-root>/CLAUDE.md          # Project guidelines
           │
           ▼
/<obsidian-vault-root>/Agent/Agent.md     # Local rules (highest priority)
```

`Agent/Agent.md` contains rules that **override** both global and project guidelines:
- User identity (for API filters)
- Timestamp handling preferences
- File protection rules
- Storage preferences

### What Belongs in CLAUDE.md

The project CLAUDE.md must establish the assistant's **mental model**:

| Section | Purpose | Why Critical |
|---------|---------|--------------|
| **Identity** | "This is an Obsidian vault for..." | Prevents coding-tool behavior |
| **Structure** | Directory layout and purpose | Correct file placement |
| **Workflows** | How processes work (inbox, organize) | Consistent behavior |
| **Tools** | Which tools for what operations | Correct tool selection |
| **Domain** | Team, project, context | Relevant responses |

## Use Cases

This architecture supports the following workflows:

### Knowledge Management
- **Inbox workflow**: New notes saved to vault root, organized via `/organize-notes`
- **Daily notes**: Auto-created in `Daily/YYYY/MM/KW/` structure
- **Knowledge base**: Searchable via Obsidian MCP (simple + semantic search)

### Work Tracking
- **Session logging**: Automatic via hooks (no manual effort)
- **Task management**: Obsidian Tasks plugin + `task-query` skill
- **External system integration**: Read via dedicated workers (e.g., issue trackers, wikis)

### Research & Documentation
- **Multi-source research**: `/research` command with worker delegation
- **Meeting notes**: Templates + transcription processing

### Session Management
- **Daily start**: `/daily-start` loads context and opens daily note
- **Daily end**: `/daily-end` summarizes and logs session
- **Git commits**: `/commit` with staging and confirmation

## Replication Guide

### Step 1: Minimal Setup

1. **Create project CLAUDE.md** with:
   - Identity statement ("This vault is for...")
   - Directory structure
   - Key workflows

2. **Configure Obsidian MCP** in `.mcp.json`:
   ```json
   {
     "mcpServers": {
       "obsidian": {
         "command": "path/to/obsidian-mcp",
         "args": [],
         "env": {
           "OBSIDIAN_API_KEY": "${OBSIDIAN_API_KEY}",
           "OBSIDIAN_REST_URL": "https://127.0.0.1:27124"
         }
       }
     }
   }
   ```

3. **Create basic commands** in `.claude/commands/`:
   - `commit.md` - Git commit workflow
   - `daily-start.md` - Session initialization

### Step 2: Add Workers (if needed)

Only add workers when MCP servers would add significant token overhead:

1. Create worker directory:
   ```
   /<obsidian-vault-root>/.claude/workers/<name>/
   ├── CLAUDE.md       # Worker instructions
   ├── .mcp.json       # Dedicated MCP servers
   └── settings.json   # Restrictive permissions
   ```

2. Copy `run-worker.sh` and JQ filters to `.shared/`

3. Create delegating skill in `.claude/skills/<name>/SKILL.md`

### Step 3: Add Hooks (optional)

1. Create hook script (Python recommended for complex logic)
2. Configure in `.claude/settings.json`
3. Keep hooks fast (<5s) - use queues for heavy work

### Step 4: User-Wide Guidelines

Create `~/.claude/CLAUDE.md` for:
- Language preferences
- Git conventions
- Technology-specific patterns
- Cross-project standards

## Metrics & Monitoring

### Token Budget Targets

| Component | Target | Notes |
|-----------|--------|-------|
| Project CLAUDE.md | <2.5k tokens | ~180 lines |
| User-wide CLAUDE.md | <1.5k tokens | ~150 lines |
| MCP tools | <15k tokens | Depends on servers |
| Base overhead | <20k tokens | Before any conversation |

### Monitoring Commands

```bash
# Count guidelines lines
wc -l ~/.claude/CLAUDE.md /<obsidian-vault-root>/CLAUDE.md

# Estimate tokens (rough: 1 line ≈ 8 tokens)
awk 'END {print NR * 8 " estimated tokens"}' CLAUDE.md

# Check worker logs
ls -la /<obsidian-vault-root>/.claude/workers/.shared/logs/

# Monitor hook queue
wc -l /<obsidian-vault-root>/.claude/hooks/.log-queue.jsonl
```

## Troubleshooting

### Assistant Ignores Instructions

1. Verify CLAUDE.md location (project root for project, `~/.claude/` for user-wide)
2. Check file size (<200 lines recommended for project CLAUDE.md)
3. Ensure critical instructions are near the top
4. Check for syntax errors in frontmatter
5. Check `Agent/Agent.md` for override rules

### Workers Not Returning Results

1. Check `run-worker.sh` has execute permission: `chmod +x run-worker.sh`
2. Validate `.mcp.json` is valid JSON: `jq . .mcp.json`
3. Verify worker CLAUDE.md includes result marker instructions
4. Check worker logs: `.claude/workers/.shared/logs/`

### Hooks Not Firing

1. Verify hook command path uses `$CLAUDE_PROJECT_DIR`
2. Check hook script is executable
3. Review timeout settings (default 5s may be too short)
4. Check system logs for error output

### High Token Usage

1. Audit MCP servers - remove unused ones
2. Move detailed instructions to skills (lazy-loaded)
3. Consider worker isolation for heavy MCP integrations
4. Use `--model haiku` for simple workers

## Current Implementation Status

This reference implementation includes:

| Component | Count | Items |
|-----------|-------|-------|
| **Commands** | 6 | commit, daily-start, daily-end, organize-notes, research, sync-jira |
| **Skills** | 5 | jira-reader, research, setup-worker, story-writer, task-query |
| **Workers** | 3 | jira-reader, research, summarizer |
| **Hooks** | 2 | session-logger.py, log-worker.py |
| **Lib modules** | 3 | queue_manager.py, transcript_parser.py, haiku_summarizer.py |

## References

- [Claude Code Documentation](https://docs.anthropic.com/en/docs/claude-code)
- [MCP Specification](https://modelcontextprotocol.io/)
- [Obsidian Local REST API](https://github.com/coddingtonbear/obsidian-local-rest-api)
- [PARA Method](https://fortelabs.com/blog/para/)
