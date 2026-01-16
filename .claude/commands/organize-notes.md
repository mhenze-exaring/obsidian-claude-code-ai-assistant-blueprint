# Organize Notes Inbox

Process loose files in vault root directory (inbox) and organize them into the proper folder structure.

## Protected Files

**NEVER move these files from vault root:**
- `CLAUDE.md`
- `README.md`

## Workflow

1. **Scan**: List ALL files directly in vault root `/` (not in subdirectories)
2. **Skip**: Ignore `CLAUDE.md` and `README.md`
3. **Skip if empty**: If no other files found, inform user and exit
4. **Normalize filenames with dates**:
   - If filename contains an ISO date (YYYY-MM-DD) anywhere, move it to the beginning
   - Examples:
     - `Kickoff Project 2025-12-10.md` → `2025-12-10 Kickoff Project.md`
     - `Meeting Notes (2025-01-15).md` → `2025-01-15 Meeting Notes.md`
     - `2025-12-10 Already Correct.md` → no change needed
   - Remove parentheses, extra spaces, and clean up the title
   - This applies to both Markdown and non-Markdown files
5. **Process Markdown files**:
   a. Read content and analyze:
      - Main topic/theme
      - Related existing notes or projects
      - Information type (project, area, resource, meeting)
   b. Determine best action:
      - **Merge**: Content belongs in existing file → append/integrate
      - **Move**: Standalone note → move to appropriate subfolder
      - **Split**: Multiple topics → split into separate files
   c. Propose improvements:
      - Add missing context from related sources
      - Improve structure (headings, lists)
      - Add relevant links to related notes
   d. Execute automatically unless uncertain
6. **Process Non-Markdown files** (attachments):
   a. Check if file belongs to a just-processed Markdown note:
      - Same name prefix
      - Referenced in the Markdown content
   b. If related: Move to same destination folder as the related note
   c. If unrelated/orphan: Move to `Archive/attachments/YYYY-MM/`
   d. Update wikilinks in related notes if filename changes
7. **Archive source**: Move processed Markdown files to `Archive/inbox/YYYY-MM/`
8. **Git**: Run `git add` for all new/modified files

## File Operations

**Important:** The vault is a git repository. Use git commands to preserve history.

### Moving Files (Markdown and Non-Markdown)

For files tracked by git:
```bash
git mv "<source>" "<destination>"
```

For untracked files:
```bash
mv "<source>" "<destination>"
git add "<destination>"
```

### Checking File Status

```bash
git status --short "<file>"
```

### For Non-Markdown Files (xlsx, pdf, png, etc.)

The Obsidian MCP tools only handle text files. Use shell commands:
1. Check if file is tracked: `git ls-files "<file>"`
2. Move with `git mv` (tracked) or `mv` + `git add` (untracked)
3. Update wikilinks in related notes via MCP tools

## Decision Confidence

- **High confidence** (auto-execute): Clear topic match, obvious destination
- **Medium confidence** (brief note): Execute but mention the decision
- **Low confidence** (ask user): Ambiguous content, multiple valid options

## Output Format

For each processed file:
```
📄 filename.md
   → [Action] destination/path/
   + [Improvements made]
   ✓ Done

📎 attachment.xlsx
   → [Move] destination/path/ (related to: note.md)
   ✓ Done
```

At end:
```
📊 Summary: X markdown files processed, Y attachments moved, Z need review
```

## Archive Structure

```
Archive/inbox/
└── YYYY-MM/
    └── original-filename.md

Archive/attachments/
└── YYYY-MM/
    └── orphan-file.pdf
```

Archived markdown files retain original content as reference.
Orphan attachments (no related note) go to `Archive/attachments/`.
