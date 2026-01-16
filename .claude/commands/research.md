---
description: The topic or question to research
---

# Research Command

Execute multi-source research for: **$ARGUMENTS**

## Execution

Invoke the `research` skill to handle this request. The skill will:

1. Start the research worker with access to configured external sources
2. Search across all relevant sources
3. Return a structured research report

## Quick Reference

**Worker command:**
```bash
.claude/workers/.shared/run-worker.sh research "$ARGUMENTS"
```

**Run with:** `run_in_background: true`, monitor via `TaskOutput`

## Available Sources

| Source | Content |
|--------|---------|
| **Obsidian Vault** | Local knowledge base, previous research |
| **External sources** | Configured in research worker (Jira, Confluence, Slack, etc.) |

## Output

The worker returns a structured markdown report with:
- Summary of findings
- Key sources with links
- Open questions

Save results to vault root `/` (inbox) if worth preserving.
