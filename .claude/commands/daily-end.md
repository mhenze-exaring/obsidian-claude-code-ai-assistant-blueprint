---
description: End-of-day session wrap-up with summary and logging
---

Execute the daily session end routine:

1. **Review Open Work** - Identify any tasks started but not completed during this session
2. **Update Agent Tasks** - Add any unfinished complex tasks to `Agent/Tasks.md`
3. **Create Session Stand** - If a complex multi-step task is incomplete:
   - Create `Agent/Tasks/YYYY-MM-DD Session Stand.md` with current state
   - Include: what was done, what's pending, any blockers, next steps
4. **Write Final Log Entry** - Append to today's session log:
   - Summary of completed work
   - Key decisions made
   - Links to created/modified files
   - "Session End" marker
5. **Work Summary** - If significant work was done, offer to create a summary note in vault root `/` (inbox)
6. **Git Commit** - Finalize changes in the repository:
   - Run `git status --porcelain` to find untracked files
   - Add all untracked files with `git add`
   - Run `git status --short` to show what will be committed
   - Present a summary to the user: list of files (added/modified/deleted) and a proposed commit message
   - **Ask the user for confirmation** before committing using AskUserQuestion
   - If confirmed, commit with the proposed message (format: "daily: YYYY-MM-DD session - brief summary")
   - If not confirmed, ask what should be changed

Report what was documented and any recommended follow-ups for next session.
