# Claude Code Knowledge Management System

An **experimentation blueprint** for transforming [Claude Code](https://docs.anthropic.com/en/docs/claude-code) from a software development assistant into a **knowledge management AI** that operates within an [Obsidian](https://obsidian.md) vault.

This system enables AI-powered workflows for personal knowledge management, work tracking, research, and documentation.

---

> [!CAUTION]
> ## ⚠️ Important Warnings - Read Before Use
> 
> ### Data Privacy & Security
> 
> **This system transmits data to external servers:**
> - All conversations and vault content accessed by Claude are sent to **Anthropic's Claude LLM servers** for processing
> - If configured, data may also be transmitted to **Atlassian** (Jira, Confluence), **Slack**, and other third-party services via MCP servers
> - Sensitive information in your notes, tasks, or documents will be processed by these external services
> 
> ### Corporate & Regulatory Compliance
> 
> **Before using this system in a professional context:**
> - Data in Jira, Confluence, and Slack may be subject to your organization's **data protection policies**
> - You **MUST consult with your Data Protection Officer (DPO)** or legal/compliance team before use
> - This system may not be compliant with GDPR, HIPAA, SOC2, or other regulatory frameworks without proper configuration and approval
> - Consider what data categories (personal data, business secrets, customer information) might be exposed
> 
> ### Disclaimer
> 
> **THE AUTHOR OF THIS PROJECT:**
> - Provides this blueprint **"AS IS"** without warranty of any kind
> - Is **NOT RESPONSIBLE** for any damages, data breaches, policy violations, or compliance issues arising from use of this system
> - Is **NOT LIABLE** for violations of corporate policies, government regulations, or contractual obligations
> - Makes **NO GUARANTEES** about data security, privacy, or regulatory compliance
> 
> **YOU ARE SOLELY RESPONSIBLE** for ensuring this system meets your organization's security requirements and complies with all applicable laws and policies.

---

> [!WARNING]
> ## Prerequisites & Requirements
> 
> **This is an experimentation blueprint, not a production-ready solution.**
> 
> ### System Requirements
> - **Tested on Linux only** — May work on macOS/Windows but is untested
> - **Docker environment required** — MCP servers run in Docker containers
> - **Claude Code CLI** must be installed and configured
> - **Obsidian** with required plugins must be running
> 
> ### Required External Tools
> - [Claude Code](https://docs.anthropic.com/en/docs/claude-code) — Anthropic's CLI tool
> - [Docker](https://www.docker.com/) — For running isolated workers
> - [Node.js](https://nodejs.org/) — For MCP servers (typically v18+)
> - Various MCP servers (see Obsidian Integration section)
> 
> ### Customization Required
> 
> **This blueprint requires significant adaptation for your use case:**
> - `CLAUDE.md` must be customized for your vault structure and workflows
> - Worker configurations need adjustment for your systems
> - MCP server selections depend on your plugin choices
> - Hooks and commands should be adapted to your workflow
> - File paths, API endpoints, and credentials must be configured
> 
> **Expect to spend time understanding and modifying the system before productive use.**

---

## Why This Exists

Claude Code is Anthropic's powerful CLI tool designed for software engineering tasks. However, its architecture—combining persistent context, tool use, and extensibility through MCP servers—makes it equally suited for **knowledge work**:

- **Session continuity**: Claude Code maintains conversation context, enabling complex multi-step workflows
- **Tool integration**: MCP (Model Context Protocol) servers provide direct vault access without copy-pasting
- **Extensibility**: Commands, skills, and hooks allow customization for any workflow
- **Local-first**: Your notes stay on your machine; Claude processes them without cloud storage (but content IS sent to Anthropic for processing)

This experimentation blueprint provides an **architecture starting point** for knowledge workers who want to explore AI assistance with:

- Daily work logging and session tracking
- Research across multiple sources (notes, issue trackers, wikis, chat archives)
- Note organization and knowledge base maintenance
- Task management and project tracking
- Meeting note processing and summarization

---

## Obsidian Integration

This system is built around **Obsidian** as the knowledge base platform. Obsidian's plugin ecosystem provides the foundation for AI integration.

### Required Plugin: Local REST API

**[obsidian-local-rest-api](https://github.com/coddingtonbear/obsidian-local-rest-api)** — The essential bridge between Claude Code and your vault.

This plugin exposes Obsidian's functionality through a secure, authenticated REST API, enabling automation of note interactions from external tools. Without it, Claude Code cannot access your vault.

**Key capabilities enabled:**
- Read, create, update, and delete notes programmatically
- PATCH method for targeted content insertion (append to headings, modify frontmatter)
- Search across the entire vault
- Execute Obsidian commands remotely

**Why it matters:** The plugin transforms Obsidian from a standalone application into an automatable system. As the README states: *"expand automation options beyond the limitations of custom URL schemes."*

### Required: MCP Server for Obsidian

An MCP (Model Context Protocol) server acts as the communication layer between Claude Code and the Local REST API. Several implementations exist:

| Server | Description | Link |
|--------|-------------|------|
| **mcp-obsidian** | Lightweight, direct REST API bridge | [MarkusPfundstein/mcp-obsidian](https://github.com/MarkusPfundstein/mcp-obsidian) |
| **obsidian-mcp-server** | Comprehensive suite with full CRUD operations | [cyanheads/obsidian-mcp-server](https://github.com/cyanheads/obsidian-mcp-server) |
| **obsidian-mcp-tools** | Plugin-based with semantic search + Templater | [jacksteamdev/obsidian-mcp-tools](https://github.com/jacksteamdev/obsidian-mcp-tools) |

**Recommendation:** Start with [MarkusPfundstein/mcp-obsidian](https://github.com/MarkusPfundstein/mcp-obsidian) for simplicity, or [jacksteamdev/obsidian-mcp-tools](https://github.com/jacksteamdev/obsidian-mcp-tools) if you want semantic search integration.

### Recommended Plugins

#### Smart Connections
**[obsidian-smart-connections](https://github.com/brianpetro/obsidian-smart-connections)** — AI-powered semantic search and note discovery.

This plugin uses local embeddings to find semantically related notes without manual linking. When combined with an MCP server that supports it (like obsidian-mcp-tools), Claude Code can perform **meaning-based searches** rather than just keyword matching.

**Key benefits:**
- Zero-setup local embeddings (no API keys required for core functionality)
- Automatic relationship discovery between notes
- Lookup view for ad-hoc semantic queries
- Privacy-by-design: all processing stays local

**Use case:** Ask Claude "find notes related to quarterly planning" and get conceptually related notes, not just keyword matches.

#### Tasks
**[obsidian-tasks](https://github.com/obsidian-tasks-group/obsidian-tasks)** — Comprehensive task management across your entire vault.

This plugin enables sophisticated task tracking with due dates, recurring tasks, and powerful query blocks. Combined with Claude Code, you can:

- Query tasks across all notes ("What's overdue?", "Show tasks tagged #project-x")
- Create tasks with proper metadata through conversation
- Track completion with timestamps

**Key features:**
- Due dates, scheduled dates, recurrence patterns
- Task queries with filtering, grouping, and sorting
- Bidirectional sync: toggle completion anywhere, source file updates automatically

#### Templater
**[Templater](https://github.com/SilentVoid13/Templater)** — Dynamic note creation with variables and JavaScript execution.

Templater enables powerful template automation. When integrated with Claude Code (especially through obsidian-mcp-tools), templates can be triggered programmatically with dynamic parameters.

**Key capabilities:**
- Variable insertion and function results in templates
- JavaScript execution for complex logic
- System command execution for external integrations

**Use case:** Ask Claude to "create a meeting note for the architecture review" and it triggers a template with auto-filled date, attendees, and agenda.

#### Dataview
**[obsidian-dataview](https://github.com/blacksmithgu/obsidian-dataview)** — Query your vault like a database.

Dataview treats your markdown files as a queryable database, enabling SQL-like queries over your notes. This is essential for the `task-query` skill in this system.

**Query capabilities:**
- Dataview Query Language (DQL) for structured queries
- DataviewJS for full JavaScript access to your vault index
- Inline expressions for dynamic content in notes

**Use case:** The `task-query` skill uses Dataview to answer questions like "What tasks did I complete this week?" by querying `file.tasks` across the vault.

### Optional Plugin: Custom Frames (for Claude Code Viewer)

For a more polished user experience, you can embed **Claude Code Viewer** directly into Obsidian.

#### What is Claude Code Viewer?

**[claude-code-viewer](https://github.com/d-kimuson/claude-code-viewer)** is a web-based client for managing Claude Code sessions. It provides:

- **Session browser**: Navigate conversation history with full-text search
- **Real-time monitoring**: Watch running tasks and their progress
- **File handling**: Upload and preview images, PDFs, text files
- **Git integration**: Built-in diff viewer with commit/push capabilities
- **Message scheduling**: Schedule prompts with cron expressions

#### Embedding in Obsidian with Custom Frames

**[Obsidian Custom Frames](https://github.com/Ellpeck/ObsidianCustomFrames)** allows embedding web applications as Obsidian panes using iframes.

**Setup steps:**

1. Install Custom Frames plugin from Obsidian Community Plugins

2. Deploy claude-code-viewer locally (follow instructions in the [repository](https://github.com/d-kimuson/claude-code-viewer))

3. Add a custom frame in plugin settings:
   ```
   Name: Claude Code
   URL: http://localhost:3000 (or your deployment URL)
   Icon: terminal (or your preference)
   ```

4. Access via Command Palette: "Custom Frames: Open Claude Code"

**Benefits:**
- Side-by-side view: Notes on one side, Claude Code on the other
- Seamless workflow: No window switching between Obsidian and terminal
- Session visibility: See conversation history while working on notes
- Mobile note-taking with desktop Claude Code access (via remote deployment)

**Note:** Custom Frames has limited mobile support. The plugin includes a "Disable on Mobile" toggle for frames that shouldn't appear on mobile clients.

---

## Use Cases

### Personal Knowledge Management

**Daily work logging** — Automatic session logging captures what you worked on, questions you asked, and outcomes. No manual journaling required.

**Research synthesis** — Query multiple sources (notes, issue trackers, wikis) through a single conversation. Claude synthesizes findings into organized notes.

**Note organization** — The `/organize-notes` command processes your inbox, analyzes content, and files notes into the appropriate folder structure.

### Professional Workflows

**Meeting note processing** — Feed meeting transcripts to Claude for summarization, action item extraction, and follow-up task creation.

**Issue tracker integration** — Workers like `jira-reader` query external systems without bloating your main context. Ask "What tickets are assigned to me?" without loading 50k tokens of API schema.

**Development story writing** — The `story-writer` skill generates properly formatted user stories from informal requirements discussions.

### Research & Documentation

**Multi-source research** — The `/research` command orchestrates workers to search across Obsidian and configured external sources simultaneously.

**Documentation generation** — Claude can draft documentation based on your notes, code comments, and existing docs.

**Knowledge base maintenance** — Regular cleanup, cross-linking suggestions, and gap identification in your knowledge base.

### Task & Project Management

**Task queries** — Ask "What did I complete this week?" or "What's overdue?" and get answers from your Obsidian Tasks data.

**Progress tracking** — Session logs provide an audit trail of work completed over time.

---

## Architecture Overview

This system uses a **layered architecture** to keep the base context lean while enabling powerful capabilities on demand:

```
┌─────────────────────────────────────────────────────────────┐
│                   Claude Code Main Instance                 │
│                                                             │
│   CLAUDE.md (~2k tokens)  +  Obsidian MCP (~12k tokens)     │
│                                                             │
│   Skills (loaded on demand)    Workers (isolated processes) │
└─────────────────────────────────────────────────────────────┘
```

### Key Concepts

| Component | Purpose | Token Impact |
|-----------|---------|--------------|
| **CLAUDE.md** | Core identity and workflows | ~2k (always loaded) |
| **MCP Server** | Vault access tools | ~12k (always loaded) |
| **Skills** | Specialized knowledge | On-demand |
| **Workers** | Isolated Claude processes with dedicated MCP | Separate context |
| **Hooks** | Event-driven automation | Zero (shell scripts) |
| **Commands** | User-triggered workflows | On-demand |

### Why Workers?

Enterprise integrations (Jira, Confluence, Slack) can add **50k+ tokens** to context. Workers solve this by:

1. Running as separate Claude CLI processes
2. Loading only their specific MCP servers
3. Returning results via stdout
4. Keeping the main instance lean

See [Agent/Architecture.md](Agent/Architecture.md) for detailed documentation of:
- Complete directory structure
- Component type comparisons and decision trees
- Worker implementation patterns
- Hook configuration
- Session logging architecture
- Replication guide for setting up your own system

---

## Getting Started

### Prerequisites

1. **Claude Code** installed and configured ([documentation](https://docs.anthropic.com/en/docs/claude-code))
2. **Obsidian** with Local REST API plugin enabled
3. **MCP server** for Obsidian configured in Claude Code
4. **Docker** installed and running (for workers)
5. **Linux environment** (other platforms untested)

### Quick Start

1. Clone or copy this vault structure to your Obsidian vault location

2. Configure the MCP server in your Claude Code settings (`.mcp.json`):
   ```json
   {
     "mcpServers": {
       "obsidian": {
         "command": "path/to/your/mcp-server",
         "env": {
           "OBSIDIAN_API_KEY": "your-api-key",
           "OBSIDIAN_REST_URL": "https://127.0.0.1:27124"
         }
       }
     }
   }
   ```

3. Copy the `.claude/` directory structure to your vault

4. **Customize `CLAUDE.md`** with your vault's purpose and structure — this is required, not optional

5. Review and adapt worker configurations in `Agent/Workers/`

6. Start a Claude Code session in your vault directory

### Customization

**This blueprint requires customization to work for your use case:**

- **CLAUDE.md** — Must be edited to match your vault structure and workflows
- **Commands** — Add or modify slash commands for your workflows
- **Skills** — Create skills for domain-specific knowledge
- **Workers** — Add workers for external system integrations; configure MCP servers
- **Hooks** — Automate repetitive tasks; adapt paths and configurations

See the [Replication Guide](Agent/Architecture.md#replication-guide) in Architecture.md for step-by-step setup instructions.

---

## Current Implementation

This experimentation blueprint includes:

| Component | Count | Examples |
|-----------|-------|----------|
| **Commands** | 6 | `/commit`, `/daily-start`, `/daily-end`, `/organize-notes`, `/research`, `/sync-jira` |
| **Skills** | 5 | `jira-reader`, `research`, `setup-worker`, `story-writer`, `task-query` |
| **Workers** | 3 | `jira-reader`, `research`, `summarizer` |
| **Hooks** | 2 | Session logging (start/prompt/end) |

### Metrics

| Metric | Value |
|--------|-------|
| Base context overhead | ~15k tokens |
| CLAUDE.md size | ~180 lines |
| Logging compliance | ~95% (automated) |

---

## Further Reading

- **[Architecture Documentation](Agent/Architecture.md)** — Detailed technical documentation and replication guide
- **[Claude Code Documentation](https://docs.anthropic.com/en/docs/claude-code)** — Official Anthropic documentation
- **[MCP Specification](https://modelcontextprotocol.io/)** — Model Context Protocol standard
- **[PARA Method](https://fortelabs.com/blog/para/)** — The organizational system this vault structure is based on

---

## Contributing

This is an experimentation blueprint meant to be adapted. If you build on this system:

- Share your adaptations and improvements
- Document new workers or skills you create
- Report issues or limitations you discover

---

## License

This experimentation blueprint is provided **AS IS** for educational and experimental use. Adapt it freely for your own knowledge management needs.

**See the warnings at the top of this document regarding data privacy, compliance, and liability.**
