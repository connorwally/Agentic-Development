---
name: sweep
description: Continuously find, test and publish independent code cleanups, monitor GitHub CI and refill a bounded queue as PRs are reviewed. Use for autonomous cleanup sweeps or a ranked preview. Use clean for a selected refactor and cleanup for retiring merged Git worktrees.
---

# Code cleanup sweep

An explicit `$sweep` run requests ongoing cleanup PRs and CI monitoring in the active session. Keep at most **5 sweep PRs awaiting review** by default. Accept a positive integer in the call, for example `$sweep 3` or `$sweep Backend --max-open 2`. This caps the backlog across this user's sweeps in the repository. There is no lifetime PR quota. Reject ambiguous or invalid limits before writing.

- Honour narrower requests. For `$sweep preview`, analysis only, or implicit selection without publication intent, inspect read-only and return ranked candidates with locations, benefits, risks and focused checks. Skip worktrees, publishing and monitoring.
- On a stop request, stop starting work and respect any instruction to stop immediately. Leave PRs open. Merging, auto-merge, approving, deleting branches and installing scheduled tasks require separate authorisation. On resumption rebuild the queue from GitHub before continuing.

## Keep the review queue filled

Read repository guidance. Check the working tree, remotes, active branches and open PRs. Avoid collisions with all in-flight work, including reviewed PRs. Check recent CI regressions before choosing a target.

Use [slots.py](scripts/slots.py) from the target repository. Set `N` to the requested limit or 5. Use the same options throughout this run.

```sh
python3 ~/.codex/skills/sweep/scripts/slots.py --max-open "$N"
```

The helper counts open PRs from same-repository `sweep/` branches authored by the authenticated account, including previous runs. A submitted human GitHub review (approval, changes requested or comment review), closure or merge frees a slot. A later dismissal still counts as having reviewed the PR. Bots, pending reviews, ordinary conversation comments and green CI do not count.

If the user explicitly says they reviewed an open sweep PR in chat, run the status command once with `--reviewed 123` for that PR number. This records the GitHub PR ID under the clone's shared Git directory for future runs and linked worktrees. Never infer review from your own actions or post a review on the user's behalf.

1. Check the queue at startup, after each publication and before starting another cleanup. Reconcile pending CI and unfinished work. Prioritise fixes for your existing PRs. A review frees capacity even while its PR stays open. Keep following CI for work you published.
2. With room, prepare one independent, reversible cleanup at a time. Refresh the base and check for overlap each time. Each PR starts from the integration branch. Never stack cleanups or begin the next stage of a dependent refactor before the prior stage lands. Continue independent work while CI runs where practical.
3. When full, keep monitoring active CI. Once idle, run the helper with `--wait`. It rechecks every two minutes for up to ten minutes. If still full, repeat the wait quietly. Resume promptly when capacity returns, including after the first five PRs. Lowering the limit lets the queue drain naturally.
4. If worthwhile candidates run out, wait for relevant changes to the base, PRs or user instructions. Check periodically with a blocking wait and rescan only on change. Never manufacture edits to fill slots. Pause publication on inconclusive GitHub data, repeated failures without new evidence or infrastructure blockers. Report the blocker and preserve work.
5. Report each PR link, reason for selection, branch, local checks, CI result and remaining review capacity as they become available. Keep idle waits quiet. Maintain the loop until stopped or blocked.

## Find and publish each cleanup

- Confirm GitHub access and fetch the target branch specified by project guidance or use the remote default. Inspect its exact commit. For preview use the requested revision or local HEAD. Use the requested area or the whole repo.
- From the repository root run `python3 ~/.codex/skills/sweep/scripts/scan.py --ref <commit>` with optional quoted paths. The [scanner](scripts/scan.py) samples repeated sequences and recent activity in committed source. Supplement it with project searches. Compare finalists by tracing real callers, state owners and tests. Look for duplicated rules, repeated setup, redundant state or confusing indirection. Prefer clear maintenance benefit with strong coverage. Skip cosmetic churn, speculative abstractions, generated or vendored code and product decisions.
- Use `git worktree add -b sweep/<slug> <path> <commit>` with a unique branch and linked worktree. Keep the original checkout untouched. Work from the new checkout.
- Apply `$clean` to the target. Preserve behaviour, indirect consumers, contracts, ordering and errors. Capture uncertain behaviour with tests first. Check callers, run focused tests and static checks, and review the whole diff and whitespace. Follow the project's local testing guide and CI requirements.
- Resolve local failures. Confirm publication is still requested, verify the repository, remote, branch and base, and recheck capacity. Commit only intended changes and push only the feature branch without force. Write a PR body covering the problem, simplification, preserved behaviour, checks and risks. Open a ready PR from this checkout through the helper, which locks across linked worktrees and rechecks capacity and the pushed commit.

```sh
python3 ~/.codex/skills/sweep/scripts/slots.py --max-open "$N" --create \
  --base "$BASE" --title "$TITLE" < "$BODY_FILE"
```

Exit 3 means the queue filled. Keep the prepared work and wait before retrying. For any other failure or interruption, reconcile the branch, remote head and PR before retrying. Avoid duplicate publication. Never bypass the capacity check.

## Verify every PR

- Follow `gh pr checks <number> --watch` after every push. Allow time for registration. Match the PR head to the tested commit and confirm all expected jobs ran or have valid skip evidence. Inspect workflow runs if checks are missing. Empty or stale results cannot establish success.
- Inspect failure summaries and logs first. Fix attributable issues within scope, rerun affected local checks, review, push to the same branch and watch again. Keep checks intact. Report the failing step, evidence link and next action for any blocker.
- Run any additional verification required by the repository against the current head and base. Recheck changed inputs. Report manual evidence separately.
