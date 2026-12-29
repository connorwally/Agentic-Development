---
name: review
description: Review a Git feature branch or current working changes for correctness, regressions and missing tests when a code review is requested.
---

Use the current task paths or explicitly named branches. Include both repositories for paired work. Read project instructions. Identify the actual default branch via the remote HEAD or use the requested base. Review the merge-base diff plus staged, unstaged and relevant untracked changes, distinguishing unrelated edits. If already on the default branch focus on working changes unless given a range.

Trace affected callers, persistence and API contracts. Check client and server compatibility, asset references and network authority where relevant. Run appropriate non-destructive checks. Keep the review read-only unless fixes were requested.

Lead with concrete findings ordered by impact. Give file and line, trigger, outcome and suggested correction. Avoid speculative issues. State explicitly when no actionable findings were found and mention checks run, coverage gaps and uncertainty.
