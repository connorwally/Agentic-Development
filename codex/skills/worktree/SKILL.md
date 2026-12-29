---
name: worktree
description: Create a named Git branch and linked worktree for isolated development when requested. Supports one or more repositories.
---

Resolve the primary repository roots with `git worktree list`. Infer scope from the task or current repo when clear. Ask only if ambiguous. Use a short kebab-case task name if none supplied.

Run `python3 ~/.codex/skills/worktree/scripts/workflow.py create --name NAME --apply ROOT [ROOT...]` once with all selected primary roots. Use quoted arguments. The helper fetches the default branch and uses the newer compatible local or remote tip. It leaves existing edits behind. Report divergence or collisions without overwriting anything.

Report the new paths, branches and bases. Use explicit working directories there for all subsequent task commands, including tests. Read applicable project instructions. Keep local secrets and generated files out of new checkouts. If a task was supplied, continue it there. Otherwise stop after setup.
