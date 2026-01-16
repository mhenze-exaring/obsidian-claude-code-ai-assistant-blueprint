---
description: Stage untracked files and commit changes with confirmation
---

Finalize changes in the repository:

1. **Find Untracked Files** - Run `git status --porcelain` to identify untracked files
2. **Stage All Changes** - Add all untracked files with `git add`
3. **Show Status** - Run `git status --short` to display what will be committed
4. **Present Summary** - Show the user:
   - List of files (added/modified/deleted)
   - A proposed commit message based on the changes
5. **Request Confirmation** - Use AskUserQuestion to ask the user before committing:
   - Option to confirm and commit
   - Option to modify the commit message
   - Option to cancel
6. **Execute Commit** - If confirmed, commit with the agreed message
   - Follow standard commit message format or user preference
