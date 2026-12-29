---
name: handoff
description: Prepare a concise, paste-ready continuation prompt for another session when asked for a handoff or context transfer.
---

Recheck the active task paths, git worktree list, branch, HEAD, status and relevant diff for each repo. Reconcile these with the conversation, including decisions and later corrections. Separate existing user edits from task changes. If Git is inapplicable, use the actual working context.

Write a short standalone prompt in chat unless a file was requested. Include the objective, exact worktree paths, branch and base, relevant files, completed changes, committed and pushed status where known, checks and results, remaining blockers and next concrete step. Mention paired repo dependencies, any pending merge or cleanup, and user constraints. Omit empty sections, secrets, raw logs and speculation. Do not change files, branches or external state to prepare a handoff.

For unfinished work, preserve unmet acceptance criteria, architectural invariants, and rejected approaches with their rationale. Note outstanding agent assignments, owned files, and any results still awaiting integration. Distinguish verified changes from agent reports. A new session may need to reclaim unfinished work. Reference relevant existing checkpoints only after checking their scope and freshness against the current state. Omit inapplicable details.
