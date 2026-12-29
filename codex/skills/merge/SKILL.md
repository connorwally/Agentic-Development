---
name: merge
description: Merge a specified or current Git feature into the local default branch when the user requests integration. Excludes review-only and cleanup requests.
---

Resolve the feature worktree roots from the current task and git worktree list. Include both client and backend when the task spans both. Never guess among unrelated branches. For an unmounted named branch use a temporary linked checkout of that existing branch.

Inspect status, the committed diff against the default branch, and any pending edits. Run project checks relevant to the changed code, including cross-repo compatibility. If task edits still need a commit, commit only clearly attributable task changes when authorized. Otherwise report the pending edits. Stop on blockers, failing checks or conflicts. Preserve unrelated changes and avoid automatic stashing.

Run `python3 ~/.codex/skills/worktree/scripts/workflow.py merge --apply FEATURE_ROOT [FEATURE_ROOT...]` with all selected paths together. It fetches and checks the default branch, previews conflicts and fast-forwards where possible. Verify each result with git status and log. Report check coverage, resulting commit IDs and any partial completion. Multiple repos are checked together but changes are sequential.

Leave branches and worktrees for $cleanup. Push the resulting default branch only on explicit request, after checking which commits would be published. If a feature was published, remind the user that remote cleanup requires the merge on the remote default branch.
