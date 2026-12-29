---
name: cleanup
description: On a request to retire a merged Git feature, remove its worktree and matching local and remote feature branches. Excludes general file cleanup and merge-only requests.
---

Scope $cleanup to the named or current task, including both repositories for paired work. Identify exact paths and branches with git worktree list and git branch -vv. Check remote identity and upstream. Skip shared, release, protected, ambiguous or unrelated branches. Never sweep all branches based on age. If the user limits cleanup to local changes, do not run the remote-deleting helper.

Run from outside the retiring directories. Preview with `python3 ~/.codex/skills/worktree/scripts/workflow.py cleanup FEATURE_ROOT [FEATURE_ROOT...]`. For an already removed worktree use `cleanup --name BRANCH PRIMARY_ROOT` instead. Inspect the preview and rerun with --apply for the requested feature when safe. Use one invocation for paired worktrees. Remote deletion is part of $cleanup. Never push the default branch as a side effect.

The helper checks ancestry locally and, for a published branch, on the remote default branch. It deletes the exact matching remote ref with an expected commit lease. Preserve work on divergence, unpushed merges, locks, uncommitted or ignored files, or inconclusive squash merges. Never force removal. Identify generated files separately from personal files if blocked.

Verify worktree list, local refs and git ls-remote --heads for the feature after execution. Report removed and retained items per repo, including any partial completion. Resume from the primary checkout.
