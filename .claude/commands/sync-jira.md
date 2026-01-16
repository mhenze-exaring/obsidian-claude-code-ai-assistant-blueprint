---
description: Manual sync of action items from external issue tracker
---

# External Issue Tracker Sync

Synchronizes action items from configured external projects.

## Step 1: Query Issue Tracker via Worker

Start the `jira-reader` worker via **Bash** (NOT Task Tool!):

```bash
.claude/workers/.shared/run-worker.sh jira-reader "Search for open issues in projects PROJECT1 and PROJECT2. For each issue return: key, summary, status, assignee, due date if set. Use JQL: project in (PROJECT1, PROJECT2) AND status != Done ORDER BY project, key"
```

Use `run_in_background: true` and monitor with `TaskOutput` until the worker finishes.

## Step 2: Parse Results

Extract from the worker output:
- Issues: Key, Summary, Status, Due Date

## Step 3: Read Current Action Items

Read `Areas/processes/Action Items.md`:
- Identify existing items (have `[XXX-NN]` links)
- Keep manual items (without links)
- Keep completed items with ✅ date

## Step 4: Update Action Items

Update `Areas/processes/Action Items.md`:

```markdown
---
synced: YYYY-MM-DD
source: External Issue Tracker
---

# Action Items

Automatically synchronized action items from external issue tracker.
Last Sync: YYYY-MM-DD

## Project 1

- [ ] [PROJ-XX](https://your-tracker.example.com/browse/PROJ-XX) Summary
...

## Manually added

[Keep all items without links]

---
*Sync configuration: [[Agent/Tasks/Sync-Config]] | Auto-synced by Agent*
```

**Formatting:**
- Checkbox: `- [ ]` for open, `- [x]` for done
- Link: `[KEY](https://your-tracker.example.com/browse/KEY)`
- Due Date: `📅 YYYY-MM-DD` (Obsidian Tasks format)
- Status marker: `⏳ In Progress` if status = "In Progress"

## Step 5: Update SyncState

Update `Agent/SyncState.md`:
- Set `last_sync` in frontmatter to today
- Update "Last Sync" in body

## Step 6: Report

Summarize:
- Number of items (open/done)
- Overdue items (due date < today)
- New items since last sync
